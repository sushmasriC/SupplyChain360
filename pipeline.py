"""Local warehouse. Money is stored in whole rupees. Dates are ISO calendar days."""
import sqlite3, random, datetime as dt, os, time, json, csv, logging, threading
from pathlib import Path
from contextlib import closing
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent
DATA=Path(os.getenv('SC_DATA',ROOT/'data'))
DATA.mkdir(parents=True,exist_ok=True)
lock=threading.Lock()
def db():
    c=sqlite3.connect(DATA/'warehouse.db',timeout=30)
    c.row_factory=sqlite3.Row
    c.execute('pragma foreign_keys=on')
    return c

def setup():
    with closing(db()) as c,c:
        c.executescript((ROOT/'schema.sql').read_text())
        if c.execute('select count(*) from dim_product').fetchone()[0]: return
        for i,name in enumerate(['Hyderabad','Mumbai','Bengaluru','Delhi','Chennai','Pune'],1):
            c.execute('insert into dim_warehouse values(?,?,?)',(i,name,['South','West','South','North','South','West'][i-1]))
        for i,name in enumerate(['Aster Works','Pico Labs','Nova Supply','Kite Industries','Orion Goods','Indus Trade','Verde Home','Axis Retail'],1):
            c.execute('insert into dim_supplier values(?,?)',(i,name))
        for i in range(1,61):
            c.execute('insert into dim_product values(?,?,?,?)',(i,['Desk','Lamp','Speaker','Chair','Monitor','Headphones'][i%6]+' '+str(i),['Furniture','Lighting','Audio','Furniture','Displays','Audio'][i%6],300+i*75))
        c.executemany('insert into dim_customer values(?,?)',[(i,'Retail' if i%4 else 'Business') for i in range(1,501)])

def source(day,n):
    r=random.Random(day.isoformat())
    for i in range(n):
        w=r.choices(range(1,7),[30,22,18,14,10,6])[0]
        s=r.randint(1,8)
        p=r.randint(1,60)
        yield dict(order_id=f'{day}-{i}',day=str(day),warehouse=w,supplier=s,product=p,customer=r.randint(1,500),qty=r.randint(1,6),price=int((300+p*75)*r.uniform(1.15,1.6)),delay=r.randint(1,5) if r.random()<s*.035 else 0,freight=r.randint(30,400))
    yield {'order_id':'bad','qty':-1}

def load(c,rows):
    ok=dup=0
    bad=[]
    for x in rows:
        try:
            d=dt.date.fromisoformat(x['day'])
            oid=x['order_id']
            w,s,p,u,q,v,l,f=[int(str(x[k])) for k in 'warehouse supplier product customer qty price delay freight'.split()]
            if not isinstance(oid,str) or not oid.strip() or len(oid)>100 or any(a<1 or a>b for a,b in zip([w,s,p,u,q,v,l+1,f+1],[6,8,60,500,10000,1000000,366,1000001])): raise ValueError('outside allowed range')
        except (TypeError,KeyError,ValueError) as e:
            bad.append((str(e),json.dumps(x)))
            continue
        c.execute('insert or ignore into dim_date values(?,?,?)',(str(d),d.month,d.year))
        key=c.execute('select sk,cost from product_history where product=? and valid_from<=? and valid_to>?',(p,str(d),str(d))).fetchone()
        if not key: raise ValueError('No matching product version')
        if not c.execute('insert into fact_sales values(?,?,?,?,?,?,?,?) on conflict(order_id) do nothing',(oid,str(d),w,s,key[0],u,q,v)).rowcount:
            dup+=1
            continue
        c.execute('insert into fact_shipment values(?,?,?)',(oid,l,f))
        ok+=1
    c.executemany('insert into rejects(reason,payload) values(?,?)',bad)
    return ok,dup,len(bad)

def run(mode='demo',payload=None,days=1):
    with lock,closing(db()) as c:
        start=time.monotonic()
        count=[0,0,0]
        try:
            with c:
                c.execute('begin immediate')
                last=c.execute('select max(day) from fact_inventory').fetchone()[0]
                for j in range(days):
                    day=dt.date.fromisoformat(last)+dt.timedelta(days=j+1) if last else dt.date.today()-dt.timedelta(days=days-1-j)
                    if mode=='demo':
                        rows=list(source(day,(330 if day.weekday()<5 else 480)+random.Random(str(day)).randint(0,90)))
                    elif mode=='csv':
                        rows=list(csv.DictReader(__import__('io').StringIO(payload)))
                    else:
                        with urlopen(os.environ['ORDERS_API'],timeout=15) as resp: rows=json.load(resp)
                    if not isinstance(rows,list) or not rows: raise ValueError('Expected order records')
                    path=DATA/'raw'/str(day)
                    path.mkdir(exist_ok=True,parents=True)
                    (path/f'{time.time_ns()}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
                    count=[a+b for a,b in zip(count,load(c,rows))]
                    if mode=='demo':
                        rng=random.Random('stock'+str(day))
                        c.executemany('insert into fact_inventory values(?,?,?,?)',((str(day),w,p,rng.randint(0,220)) for w in range(1,7) for p in range(1,61)))
                if c.execute('select count(*) from fact_sales left join fact_shipment using(order_id) where delay is null').fetchone()[0]: raise ValueError('Shipment reconciliation failed')
                c.execute('insert into runs values(current_timestamp,?,?,?,?,?,?)',(mode,*count,round(time.monotonic()-start,3),'Complete'))
        except Exception as e:
            with c:c.execute('insert into runs values(current_timestamp,?,0,0,0,?,?)',(mode,round(time.monotonic()-start,3),'Failed • '+type(e).__name__))
            logging.exception('Load failed')
            raise
        return dict(zip(['loaded','duplicates','rejected'],count))
def init():
    setup()
    with closing(db()) as c:
        if not c.execute('select 1 from runs where status="Complete"').fetchone() and os.getenv('SEED','1')=='1':run(days=365)
if __name__=='__main__':
    import sys
    setup()
    print(run('api' if '--api' in sys.argv else 'demo'))

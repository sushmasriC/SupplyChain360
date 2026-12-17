from flask import Flask,request,jsonify,Response
from pipeline import ROOT,db,init,run,closing,os,json,dt
import hmac, urllib.request
from business_reports import plans, match, describe
app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=3000000
def public_demo():
    return os.getenv('PUBLIC_DEMO') == '1'

@app.before_request
def guard():
    if request.path=='/health':return
    if public_demo() and request.path=='/load':
        return 'This public demo is read-only. Run the project locally to import data.',403
    secret=os.getenv('APP_PASSWORD')
    if secret and (not request.authorization or not hmac.compare_digest((request.authorization.password or '').encode(),secret.encode())):
        return Response('Sign in',401,{'WWW-Authenticate':'Basic realm="SupplyChain360"'})
    if request.method=='POST' and request.headers.get('X-SC')!='1':return 'Invalid request',403
@app.get('/health')
def health():return 'ok'
@app.get('/')
def index():return app.send_static_file('index.html')
@app.post('/load')
def ingest():
    try:
        mode=request.args.get('mode','demo')
        if mode not in ['csv','demo','api']:return 'Unknown input',400
        if mode=='api' and not os.getenv('ORDERS_API'):return 'Set ORDERS_API on the server first.',400
        return run(mode,request.data.decode('utf-8-sig'))
    except Exception:return 'Import failed. Check the server log and file format.',400

def query(c,q,args=()):return [dict(r) for r in c.execute(q,args)]
def filters(c):
    city=request.args.get('city','')
    try:n=int(request.args.get('days','30'))
    except (TypeError,ValueError):n=30
    if n not in (7,30,90,180,365):n=30
    end=c.execute("select coalesce(max(day),date('now')) from fact_sales").fetchone()[0]
    begin=str(dt.date.fromisoformat(end)-dt.timedelta(days=n-1))
    return end,begin,city
@app.get('/dashboard')
def dashboard():
    with closing(db()) as c:
        c.execute('begin')
        end,begin,city=filters(c)
        c.execute("create temp table period as select * from sales where day between ? and ? and (?='' or city=?)",(begin,end,city,city))
        def q(sql):return query(c,sql)
        metrics='sum(revenue) revenue,sum(profit) profit,count(*) orders,round(100.0*avg(delay=0),1) punctual'
        n=(dt.date.fromisoformat(end)-dt.date.fromisoformat(begin)).days+1
        prior=str(dt.date.fromisoformat(begin)-dt.timedelta(days=n))
        previous=query(c,"select "+metrics+",count(distinct day) coverage from sales where day>=? and day<? and (?='' or city=?)",(prior,begin,city,city))[0]
        return dict(previous=previous,prior=prior,days=n,history=q("select count(*) orders,min(day) first_day,max(day) last_day from fact_sales")[0],end=end,begin=begin,cities=[r[0] for r in c.execute('select city from dim_warehouse order by city')],
            daily=q('select day,'+metrics+' from period group by day order by day'),
            total=q('select '+metrics+' from period')[0],
            categories=q('select category,sum(revenue) revenue from period group by category order by revenue desc'),
            products=q('select name,category,sum(qty) units,sum(revenue) revenue,sum(profit) profit from period group by name,category order by revenue desc'),
            hubs=q('select city,region,'+metrics+' from period group by city,region order by revenue desc'),
            vendors=q('with summary as (select vendor,count(*) shipments,sum(delay>0) late,round(avg(delay),2) delay_days,sum(freight) freight,round(100.0*avg(delay=0),1) punctual from period group by vendor) select dense_rank() over(order by punctual desc) rank,* from summary order by rank'),
            lanes=q('select vendor,city,count(*) shipments,sum(delay>0) late,round(avg(delay),2) average_days from period group by vendor,city order by late desc'),
            inventory=query(c,"with demand as (select city,name,sum(qty) sold from sales where day between date((select max(day) from fact_inventory),'-29 days') and (select max(day) from fact_inventory) group by city,name) select stock.*,coalesce(sold,0) sold_30d,round(30.0*units/nullif(sold,0),1) cover_days from stock left join demand using(city,name) where day=(select max(day) from fact_inventory) and (?='' or city=?) order by units",(city,city)),
            jobs=q('select * from runs order by rowid desc limit 50'),errors=q('select reason,count(*) records from rejects group by reason'),
            ai=bool(os.getenv('GEMINI_API_KEY')) and not public_demo(),read_only=public_demo())
def gemini(prompt):
    url='https://generativelanguage.googleapis.com/v1beta/models/'+os.getenv('GEMINI_MODEL','gemini-2.5-flash')+':generateContent'
    req=urllib.request.Request(url,json.dumps({'contents':[{'parts':[{'text':prompt}]}]}).encode(),{'x-goog-api-key':os.environ['GEMINI_API_KEY'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=25) as res:return json.load(res)['candidates'][0]['content']['parts'][-1]['text'].strip()
@app.post('/ask')
def ask():
    question=request.get_data(as_text=True).strip()[:500]
    key=match(question)
    ai=False
    ai_note=None
    if os.getenv('GEMINI_API_KEY') and not public_demo():
        try:
            sql=gemini('Return only one exact SQL statement copied from this whitelist matching the question, or NONE. '+json.dumps(plans)+' Question: '+question)
            if sql in plans.values():
                key=list(plans)[list(plans.values()).index(sql)]
                ai=True
        except Exception:
            pass
    if not key:return 'Try a supported report: supplier delays, most late shipments, lowest stock, city revenue, top products or last month revenue.',400
    with closing(db()) as c:
        c.execute('pragma query_only=on')
        c.execute('begin')
        rows=query(c,plans[key])
        first_day,last_day=c.execute('select min(day),max(day) from fact_sales').fetchone()
        stock_day=c.execute('select max(day) from fact_inventory').fetchone()[0]
    report=describe(key,rows,first_day,last_day,stock_day)
    if ai and rows:
        try:
            ai_note=gemini('Give one short interpretation of the selected report based ONLY on these results. Do not invent additional numbers, causes, or recommendations. Report: '+report['title']+' Scope: '+report['scope']+' Results: '+json.dumps(rows))
        except Exception:
            pass
    return dict(**report,rows=rows,sql=plans[key],engine='Gemini' if ai else 'Offline SQL templates',report=key,ai_note=ai_note)
if __name__=='__main__':
    from waitress import serve
    init()
    host=os.getenv('HOST','127.0.0.1')
    if host!='127.0.0.1' and not os.getenv('APP_PASSWORD') and not public_demo():raise SystemExit('Set APP_PASSWORD for remote access')
    serve(app,host=host,port=int(os.getenv('PORT','8080')))

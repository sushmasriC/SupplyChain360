"""Publish reconciled warehouse snapshots for Spark, PostgreSQL, MongoDB and Power BI."""
from pipeline import *
import sys
tables='dim_product dim_customer dim_supplier dim_warehouse dim_date product_history fact_sales fact_shipment fact_inventory sales stock runs'.split()
out=DATA/'bi'
def snapshot():
    out.mkdir(exist_ok=True)
    with closing(db()) as c:
        c.execute('begin')
        for t in tables:
            cur=c.execute('select * from '+t)
            with (out/(t+'.csv')).open('w',newline='',encoding='utf8') as f:
                w=csv.writer(f)
                w.writerow([d[0] for d in cur.description])
                w.writerows(cur)
def spark():
    from pyspark.sql import SparkSession,Window,functions as F
    s=SparkSession.builder.appName('SupplyChain360').config('spark.sql.shuffle.partitions',4).getOrCreate()
    try:
        def read(t):return s.read.csv(str(out/(t+'.csv')),header=True,inferSchema=True)
        clean=read('fact_sales').dropna().filter('qty>0').dropDuplicates(['order_id'])
        df=clean.join(read('product_history').select('sk','cost','product'),'sk').join(read('fact_shipment'),'order_id').join(read('dim_warehouse'),'warehouse')
        df=df.withColumn('revenue',F.col('qty')*F.col('price').cast('long')).withColumn('profit',F.expr('revenue-qty*cost-freight')).cache()
        df.createOrReplaceTempView('orders')
        daily=s.sql('select city,day,sum(revenue) revenue,sum(profit) profit,count(*) orders from orders group by city,day')
        daily=daily.withColumn('prior_revenue',F.lag('revenue').over(Window.partitionBy('city').orderBy('day')))
        if df.select('revenue').rdd.map(lambda r:r[0]).sum()!=read('sales').agg(F.sum('revenue')).first()[0]:raise ValueError('Revenue mismatch')
        df.withColumn('month',F.date_format('day','yyyy-MM')).write.mode('overwrite').partitionBy('month').parquet(str(DATA/'silver'))
        daily.write.mode('overwrite').parquet(str(DATA/'gold'))
    finally:s.stop()
def postgres():
    import psycopg
    with psycopg.connect(os.environ['PG_DSN']) as pg,closing(db()) as c:
        pg.execute('create schema if not exists supply360')
        pg.execute('set search_path to supply360')
        for t in tables:
            cols=','.join('"'+r[1]+'" '+('bigint' if r[2].upper()=='INTEGER' or r[1] in ['revenue','profit','valuation'] else 'double precision' if r[2].upper()=='REAL' else 'text') for r in c.execute('pragma table_info('+t+')'))
            pg.execute(f'create table if not exists {t} ({cols})')
            pg.execute(f'truncate {t}')
            with pg.cursor().copy(f'copy {t} from stdin with (format csv,header true)') as cp,(out/(t+'.csv')).open('rb') as f:
                while chunk:=f.read(65536):cp.write(chunk)
        pg.execute((ROOT/'postgres.sql').read_text(),prepare=False)
        pg.execute('call refresh_daily()')
def mongo(client):
    col=client.supply360.tracking
    for path in sorted((DATA/'raw').glob('*/*.jsonl')):
        with path.open() as f:
            for i,line in enumerate(f):
                r=json.loads(line)
                if isinstance(r,dict) and 'freight' in r:
                    col.update_one({'_id':path.parent.name+'-'+path.name+'-'+str(i)},{'$set':{'order':r.get('order_id'),'shipping':{'delay':r.get('delay'),'cost':r['freight']},'raw':r}},upsert=True)
    col.create_index('shipping.delay')
    print('Late source events',col.count_documents({'shipping.delay':{'$gt':0}}))
if __name__=='__main__':
    init()
    snapshot()
    if '--spark' in sys.argv:spark()
    if '--postgres' in sys.argv:postgres()
    if '--mongo' in sys.argv:
        from pymongo import MongoClient
        with MongoClient(os.environ['MONGO_URI']) as client:mongo(client)

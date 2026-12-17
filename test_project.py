import unittest, tempfile, os
temp=tempfile.TemporaryDirectory()
os.environ['SC_DATA']=temp.name
os.environ['SEED']='1'
for k in ['GEMINI_API_KEY','APP_PASSWORD']:os.environ.pop(k,None)
import pipeline as p
from app import app
import export
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p.DATA=p.Path(temp.name)
        export.out=p.DATA/"bi"
        os.environ["SEED"]="1"
        p.init()
        cls.client=app.test_client()
    def test_dashboard(self):
        d=self.client.get('/dashboard?city=Hyderabad&days=7').json
        self.assertEqual(len(d['daily']),7)
        self.assertEqual(len(d['inventory']),60)
        self.assertEqual(sum(r['revenue'] for r in d['products']),d['total']['revenue'])
        self.assertEqual(sum(r['shipments'] for r in d['vendors']),d['total']['orders'])
    def test_duplicate(self):
        csv=(p.ROOT/'static/example.csv').read_bytes()
        for i in range(2):
            r=self.client.post('/load?mode=csv',headers={'X-SC':'1'},data=csv).json
            self.assertEqual(r['duplicates'],i)
            self.assertEqual(r['loaded'],1-i)
    def test_errors(self):
        with self.assertRaises(ValueError),self.assertLogs(level='ERROR'):p.run('csv','')
        with p.closing(p.db()) as c:
            self.assertEqual(c.execute('pragma integrity_check').fetchone()[0],'ok')
            self.assertFalse(c.execute('pragma foreign_key_check').fetchall())
            self.assertGreaterEqual(c.execute('select count(*) from rejects').fetchone()[0],90)
    def test_sql(self):
        for q in ['stock','supplier','last month','products','revenue']:
            r=self.client.post('/ask',headers={'X-SC':'1'},data=q).json
            self.assertTrue(r['rows'])
    def test_scd(self):
        with p.closing(p.db()) as c:
            c.execute('update dim_product set cost=234 where product=1')
            self.assertEqual(c.execute('select count(*) from product_history where product=1').fetchone()[0],2)
            c.rollback()
    def test_access(self):
        self.assertEqual(self.client.post('/load').status_code,403)
        os.environ['APP_PASSWORD']='test'
        try:self.assertEqual(self.client.get('/dashboard').status_code,401)
        finally:os.environ.pop('APP_PASSWORD')
    def test_public_demo(self):
        from unittest.mock import patch
        with patch.dict(os.environ,{'PUBLIC_DEMO':'1','GEMINI_API_KEY':'unused'}):
            with self.client.get('/') as resp:self.assertEqual(resp.status_code,200)
            self.assertEqual(self.client.get('/health').status_code,200)
            d=self.client.get('/dashboard').json
            self.assertTrue(d['read_only'])
            self.assertFalse(d['ai'])
            for mode in ('demo','csv','api'):
                self.assertEqual(self.client.post('/load?mode='+mode,headers={'X-SC':'1'},data='').status_code,403)
            with patch('app.gemini',side_effect=AssertionError('Public demo should not call Gemini')):
                r=self.client.post('/ask',headers={'X-SC':'1'},data='stock')
                self.assertEqual(r.status_code,200)
                self.assertEqual(r.json['engine'],'Offline SQL templates')
        self.assertFalse(self.client.get('/dashboard').json['read_only'])
    def test_csv_export(self):
        export.snapshot()
        self.assertTrue((export.out/'sales.csv').exists())
    def test_year(self):
        d=self.client.get('/dashboard?days=365').json
        self.assertEqual(len(d['daily']),365)
        self.assertGreater(d['total']['orders'],140000)
        self.assertEqual(sum(r['revenue'] for r in d['categories']),d['total']['revenue'])
    def test_previous_period(self):
        d=self.client.get('/dashboard?city=Pune&days=30').json
        with p.closing(p.db()) as c:
            revenue=c.execute("select sum(price*qty) from fact_sales where warehouse=6 and day>=? and day<?",(d['prior'],d['begin'])).fetchone()[0]
        self.assertEqual(d['previous']['revenue'],revenue)
        self.assertEqual(d['previous']['coverage'],30)
    def test_inventory_cover(self):
        d=self.client.get('/dashboard?days=30').json
        for row in d['inventory']:
            if row['sold_30d']:
                self.assertLessEqual(abs(row['cover_days']-30*row['units']/row['sold_30d']),0.05001)
            else:self.assertIsNone(row['cover_days'])
    def test_supplier_breakdown(self):
        d=self.client.get('/dashboard?days=7').json
        for v in d['vendors']:
            self.assertEqual(sum(r['late'] for r in d['lanes'] if r['vendor']==v['vendor']),v['late'])
    def test_ask_stock_and_report_scope(self):
        r=self.client.post('/ask',data='Which warehouse has the lowest stock?',headers={'X-SC':'1'}).json
        self.assertEqual(r['report'],'stock')
        self.assertEqual(r['headline'],r['rows'][0]['city'])
        self.assertEqual(r['rows'][0]['units'],min(x['units'] for x in r['rows']))
        self.assertEqual(len(r['rows']),6)
        self.assertIn('inventory snapshot',r['scope'])
        self.assertIn(str(r['rows'][0]['units']),r['value'].replace(',',''))
        self.assertIn('recommendation',r)
        self.assertEqual(r['chart']['metrics'][0]['key'],'units')
    def test_ask_supplier_metrics(self):
        for question,key,sort in [('highest average supplier delay','supplier','average_delay_days'),('most late shipments from suppliers','supplier_count','late_shipments')]:
            r=self.client.post('/ask',data=question,headers={'X-SC':'1'}).json
            self.assertEqual(r['report'],key)
            self.assertEqual(r['chart']['metrics'][0]['key'],sort)
            self.assertEqual(r['rows'][0][sort],max(x[sort] for x in r['rows']))
            for x in r['rows']:
                self.assertAlmostEqual(x['late_rate_pct'],100*x['late_shipments']/x['shipments'],delta=.051)
    def test_ask_business_values(self):
        for question,key,sort,label in [('city revenue','revenue','revenue_inr','city'),('last month revenue','month','revenue_inr','month'),('top products','product','units','name')]:
            r=self.client.post('/ask',data=question,headers={'X-SC':'1'}).json
            self.assertEqual(r['report'],key)
            self.assertEqual(r['chart']['label_key'],label)
            self.assertEqual(r['rows'][0][sort],max(x[sort] for x in r['rows']))
            self.assertIn(r['rows'][0],r['rows'])
            self.assertNotIn('First result',r['summary'])
            for m in r['chart']['metrics']:
                self.assertIn(m['key'],r['rows'][0])
    def test_ask_empty_and_unsupported(self):
        from business_reports import describe
        for k in ('stock','supplier','supplier_count','month','product','revenue'):
            r=describe(k,[],None,None,None)
            self.assertEqual(r['headline'],'No matching records')
        r=self.client.post('/ask',data='weather forecast',headers={'X-SC':'1'})
        self.assertEqual(r.status_code,400)
if __name__=='__main__':unittest.main()

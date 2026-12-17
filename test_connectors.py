import tempfile,os,unittest
from unittest.mock import patch
tmp=tempfile.TemporaryDirectory()
os.environ['SC_DATA']=tmp.name
os.environ.pop('APP_PASSWORD',None)
import app,pipeline,export,mongo_source,io,json
class Integration(unittest.TestCase):
    def setUp(self):
        pipeline.DATA=pipeline.Path(tmp.name)
    def test_api_ai(self):
        pipeline.setup()
        records=list(pipeline.source(pipeline.dt.date.today(),5))
        with patch.dict(os.environ,{'ORDERS_API':'https://example.invalid','GEMINI_API_KEY':'fake'}),patch('pipeline.urlopen',return_value=io.BytesIO(json.dumps(records).encode())):
            self.assertEqual(pipeline.run('api')['loaded'],5)
            with patch('app.gemini',side_effect=[app.plans['supplier'],'Summary']):
                self.assertEqual(app.app.test_client().post('/ask',data='supplier',headers={'X-SC':'1'}).json['engine'],'Gemini')
            with patch('app.gemini',return_value='DELETE FROM sales'):
                self.assertEqual(app.app.test_client().post('/ask',data='supplier',headers={'X-SC':'1'}).json['engine'],'Offline SQL templates')
    def test_mongo(self):
        import mongomock
        pipeline.setup()
        m=mongomock.MongoClient()
        doc=next(pipeline.source(pipeline.dt.date.today(),1))
        doc.update(order_id='mongo-a',shipping={'delay':1,'freight':40})
        m.supply360.inbox.insert_one(doc)
        self.assertEqual(mongo_source.sync(m.supply360.inbox)['loaded'],1)
        export.mongo(m)
        self.assertTrue(m.supply360.tracking.find_one({'order':'mongo-a'}))
if __name__=='__main__':unittest.main()

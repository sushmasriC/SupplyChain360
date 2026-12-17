"""Import order documents from a MongoDB inbox, preserving nested shipping fields."""
import csv,io,os
from pipeline import setup,run
def sync(collection):
    stream=io.StringIO()
    w=csv.writer(stream)
    keys='order_id day warehouse supplier product customer qty price'.split()
    w.writerow(keys+['delay','freight'])
    for r in collection.find({'processed':{'$ne':True}}):
        w.writerow([r.get(k) for k in keys]+[r.get('shipping',{}).get(k) for k in ('delay','freight')])
    return run('csv',stream.getvalue()) if stream.tell()>len(','.join(keys+['delay','freight']))+2 else {}
if __name__=='__main__':
    from pymongo import MongoClient
    setup()
    with MongoClient(os.environ['MONGO_URI']) as client:print(sync(client.supply360.inbox))

"""Generate a portable Power BI project with local CSV source paths."""
from export import *
import csv,json,hashlib
root=ROOT/'PowerBI'
report=root/'Operations.Report'
model=root/'Operations.SemanticModel'
def save(path,obj):
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(obj,indent=2),encoding='utf8')
def build():
    save(root/'Operations.pbip',{'version':'1.0','artifacts':[{'report':{'path':'Operations.Report'}}],'settings':{'enableAutoRecovery':True}})
    save(report/'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../Operations.SemanticModel'}}})
    save(model/'definition.pbism',{'version':'1.0','settings':{}})
    tables=[]
    for t in ['sales','stock','runs']:
        with (out/(t+'.csv')).open() as f:keys=next(csv.reader(f))
        cols=[]
        types=[]
        for k in keys:
            kind='int64' if k in 'qty revenue profit delay freight units valuation loaded duplicates rejected'.split() else 'double' if k=='seconds' else 'string'
            cols.append({'name':k,'dataType':kind,'sourceColumn':k})
            types.append('{"'+k+'", '+{'int64':'Int64.Type','double':'type number','string':'type text'}[kind]+'}')
        source='let Source = Csv.Document(File.Contents("'+str(out/(t+'.csv'))+'"),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]), Typed = Table.TransformColumnTypes(Headers,{'+','.join(types)+'},"en-US") in Typed'
        tables.append({'name':t,'columns':cols,'partitions':[{'name':t,'mode':'import','source':{'type':'m','expression':source}}],'measures':[]})
    pages=[]
    def ident(s):return hashlib.sha256(s.encode()).hexdigest()[:20]
    definition=report/'definition'
    save(definition/'version.json',{'version':'2.0.0'})
    save(definition/'report.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/2.0.0/schema.json','themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.59','type':'SharedResources'}}})
    for idx,(title,plots) in enumerate([
        ('Sales & delivery',[('city','Revenue','SUM(sales[revenue])'),('category','Contribution','SUM(sales[profit])'),('vendor','Late deliveries','COUNTROWS(FILTER(sales,sales[delay]>0))'),('day','Freight cost','SUM(sales[freight])')]),
        ('Inventory',[('city','Latest units','CALCULATE(SUM(stock[units]),stock[day]=MAX(stock[day]))'),('category','Latest value','CALCULATE(SUM(stock[valuation]),stock[day]=MAX(stock[day]))'),('state','Latest positions','CALCULATE(COUNTROWS(stock),stock[day]=MAX(stock[day]))'),('day','Stock history','SUM(stock[units])')]),
        ('Operations',[('source','Accepted','SUM(runs[loaded])'),('source','Invalid','SUM(runs[rejected])'),('status','Executions','COUNTROWS(runs)'),('started','Elapsed seconds','SUM(runs[seconds])')])]):
        t=tables[idx]['name']
        pid=ident(title)
        pages.append(pid)
        folder=definition/'pages'/pid
        save(folder/'page.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json','name':pid,'displayName':title,'displayOption':'FitToPage','width':1280,'height':720})
        for j,(axis,label,expr) in enumerate(plots):
            tables[idx]['measures'].append({'name':label,'expression':expr})
            vid=ident(label)
            def field(kind,key):return {'projections':[{'field':{kind:{'Expression':{'SourceRef':{'Entity':t}},'Property':key}},'queryRef':t+'.'+key}]}
            save(folder/'visuals'/vid/'visual.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.1.0/schema.json','name':vid,'position':{'x':16+j%2*636,'y':16+j//2*356,'width':612,'height':332,'z':j,'tabOrder':j},'visual':{'visualType':'lineChart' if j==3 else 'clusteredBarChart','query':{'queryState':{'Category':field('Column',axis),'Y':field('Measure',label)}}}})
    save(definition/'pages'/'pages.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json','pageOrder':pages,'activePageName':pages[0]})
    save(model/'model.bim',{'name':'Operations','compatibilityLevel':1600,'model':{'culture':'en-US','tables':tables}})
if __name__=='__main__':
    init()
    snapshot()
    build()
    print('Open',root/'Operations.pbip')

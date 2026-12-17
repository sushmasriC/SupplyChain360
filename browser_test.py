from tempfile import TemporaryDirectory
import os
tmp=TemporaryDirectory()
os.environ['SC_DATA']=tmp.name
from app import app,init,ROOT
from playwright.sync_api import sync_playwright
init()
client=app.test_client()
def handle(route):
    r=route.request
    res=client.open(r.url.split('local.test')[1],method=r.method,headers={'X-SC':r.headers.get('x-sc','')},data=r.post_data_buffer)
    route.fulfill(status=res.status_code,body=res.data,content_type=res.content_type)
with sync_playwright() as p:
    import shutil
    b=p.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
    page=b.new_page()
    page.set_default_timeout(25000)
    page.route('**/*',handle)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://local.test/')
    page.wait_for_selector('#plot')
    page.wait_for_selector('#plot canvas')
    page.wait_for_timeout(600)
    if os.getenv('CAPTURE'):page.screenshot(path='viewport.png')
    page.select_option('#metric','orders')
    page.select_option('#category','Audio')
    assert page.locator('#products tbody tr').count()==20
    for width in (1440,390):
        page.set_viewport_size(dict(width=width,height=900))
        for i in range(5):
            page.locator('nav button').nth(i).click()
            assert page.evaluate('document.body.scrollWidth<=innerWidth'),(width,i)
            if i==0:
                page.select_option('#city','Hyderabad')
                page.wait_for_function("data.hubs.length===1")
                page.select_option('#days','7')
                page.wait_for_function("data.daily.length===7")
                page.wait_for_selector('#mix canvas')
            if i==1:
                page.select_option('#state','Reorder')
                assert page.locator('tbody tr').count()
            if i==2:
                page.select_option('#supplier',index=0)
                assert page.locator('#lanes tbody tr').count()
            if i==3 and os.getenv('PUBLIC_DEMO')=='1':
                assert page.get_by_text('Pipeline demonstration',exact=True).is_visible()
                assert page.locator('#file').count()==0
            elif i==3:
                page.set_input_files('#file',ROOT/'static/example.csv')
                page.get_by_text('Import CSV').click()
                page.wait_for_function("document.querySelector('#notice').textContent.startsWith('Loaded')")
                print(page.inner_text('#notice'))
            if i==4:
                for label,n in [('Lowest stock',6),('Supplier delays',8),('Most late shipments',8),('City revenue',6),('Last month revenue',1),('Top products',10)]:
                    page.get_by_role('button',name=label,exact=True).click()
                    page.wait_for_selector('#answer-headline')
                    page.wait_for_selector('#ask-plot canvas')
                    assert page.locator('#answer-table tbody tr').count()==n
                    assert page.locator('#ask-sql').is_hidden()
                    page.locator('#sql-details summary').click()
                    assert page.locator('#ask-sql').is_visible()
                    assert 'select' in page.locator('#ask-sql').inner_text().lower()
                    page.locator('#copy-sql').click()
                    page.wait_for_function("document.getElementById('copy-status').textContent.length>0")
                    if label=='Supplier delays':
                        page.select_option('#ask-metric','2')
                        assert 'Late delivery rate' in page.locator('#ask-chart-detail').inner_text()
                    if label=='Lowest stock':
                        page.locator('#sql-details summary').click()
                        page.wait_for_timeout(450)
                        page.evaluate("document.getElementById('ask-plot').scrollIntoView({block:'center'})")
                        page.wait_for_timeout(100)
                        coords=page.evaluate("""() => {const el=document.getElementById('ask-plot'); const r=el.getBoundingClientRect(); const g=echarts.getInstanceByDom(el);const xy=g.convertToPixel({xAxisIndex:0,yAxisIndex:0},[askReport.rows[2].units/2,askReport.rows[2].city]);return [r.left+xy[0],r.top+xy[1]];}""")
                        page.mouse.click(*coords)
                        page.wait_for_function("document.querySelectorAll('#answer-table tbody tr')[2].classList.contains('report-highlight')")
                        page.evaluate("window.scrollTo(0,0)")
                        if os.getenv('CAPTURE'):page.screenshot(path=f'ask-{width}.png',full_page=True)
                        if width==1440:
                            with page.expect_download() as download:
                                page.locator('#answer-table button').click()
                            assert download.value.suggested_filename.endswith('.csv')
                    assert page.evaluate('document.body.scrollWidth<=innerWidth'),(width,label)
                page.get_by_role('textbox',name='Business question').fill('weather forecast')
                page.get_by_role('button',name='Ask 360',exact=False).last.click()
                page.wait_for_selector('#result article h2:text("Unable to show this report")')
    assert not errors,errors
    b.close()

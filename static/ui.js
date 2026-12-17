const $=s=>document.querySelector(s), view=$('section'), note=$('#notice'), hub=$('#city'), period=$('#days');
const names=['Overview','Inventory','Suppliers','Pipelines','Ask 360'],paths=['M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z','M2 7l10-5 10 5v10l-10 5-10-5z M2 7l10 5 10-5 M12 12v10','M2 5h13v12H2z M15 9h4l3 4v4h-7 M8 19a2 2 0 1 1-4 0a2 2 0 1 1 4 0 M21 19a2 2 0 1 1-4 0a2 2 0 1 1 4 0','M2 3h6v6H2z M16 15h6v6h-6z M8 6h7v6h4v3 M5 9v9h11','M10 3l2.5 7 7 2.5-7 2.5-2.5 7-2.5-7-7-2.5L7.5 10z M19 1v7 M15.5 4.5h7'];
let data,page=0,sets=[],serial=0;
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const num=x=>Number(x||0).toLocaleString('en-IN'), cash=x=>'₹'+num(x), compact=x=>'₹'+Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:2}).format(x||0);
const colors=['#098879','#536bd0','#f5ab4f','#a477cd','#669baa'];
$('nav').innerHTML=names.map((n,i)=>`<button onclick="show(${i})"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="${paths[i]}"/></svg>${n}</button>`).join('');
async function refresh(){
 let id=++serial;
 try{
 let r=await fetch('/dashboard?'+new URLSearchParams({city:hub.value,days:period.value}));
 if(!r.ok)throw Error('Unable to read warehouse');
 let d=await r.json();if(id!==serial)return;data=d;
 if(!hub.children.length)hub.innerHTML='<option value="">All warehouses</option>'+d.cities.map(c=>'<option>'+esc(c)+'</option>').join('');
 show(page)
 }catch(e){note.textContent=e.message}
}
hub.onchange=period.onchange=refresh;
function cards(list){return '<div class=cards>'+list.map(([k,v,s],i)=>`<article><small><i style="background:${colors[i]}"></i>${k}</small><div class=num>${v}</div><small>${s}</small></article>`).join('')+'</div>'}
function table(rows){
 if(!rows.length)return '<p>No records in this selection.</p>';
 let keys=Object.keys(rows[0]);
 return '<div class=scroll><table><thead><tr>'+keys.map(k=>'<th>'+esc(k.replaceAll('_',' '))+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+keys.map(k=>{
 let x=r[k],v=typeof x==='number'?num(x):esc(x);
 if(['profit','revenue','valuation','freight','profit_inr','revenue_inr'].includes(k))v=cash(x);
 if(k==='punctual'||k==='late_rate_pct')v+='%';if(k==='cover_days'&&x!=null&&x<7)v='<span class="warn">'+v+'</span>';
 if(k==='state'||k==='status')v='<span class="'+(['Complete','Healthy'].includes(x)?'good':'warn')+'">'+v+'</span>';
 return '<td>'+v+'</td>'}).join('')+'</tr>').join('')+'</tbody></table></div>'
}
function grid(title,rows){
 let id=sets.push({rows,title})-1;
 return `<article><div class=row><h2>${title}</h2><button onclick="downloadSet(${id})">↓ CSV</button></div><br>${table(rows)}</article>`
}
function downloadSet(id){
 let {rows,title}=sets[id];if(!rows.length){note.textContent='No records to export';return}
 let csv=[Object.keys(rows[0]),...rows.map(Object.values)].map(line=>line.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n');
 let a=document.createElement('a');a.download=title+'.csv';a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
function show(i){
 if(i!==page)window.scrollTo(0,0);page=i;if(!data)return;sets=[];note.textContent='';
 document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',i===j));
 $('h1').textContent=['Operations overview','Inventory health','Supplier performance','Data pipelines','Ask 360'][i];
 $('#filters').style.display=i>2?'none':'flex';period.hidden=i===1;
 let d=data,t=d.total,a=d.inventory,v=d.vendors,j=d.jobs, sum=(rows,k)=>rows.reduce((n,r)=>n+r[k],0);
 $('#range').textContent=i===1?'Latest simulation snapshot • '+(a[0]?.day||'No stock data'):i===3?'All sources • Last 50 runs • UTC':i===4?'Full warehouse history • '+(d.ai?'Gemini configured':'Offline SQL templates'):d.begin+'  —  '+d.end+'  ·  Order dates';
 clearCharts();
 $('aside small').innerHTML=(d.read_only?'Public read-only demo':'Synthetic demo')+' · INR · '+num(d.history.orders)+' total orders';
 if(!i){overview(d,t)
 }else if(i===1){
 view.innerHTML=cards([['Units on hand',num(sum(a,'units')),'All products'],['Stock value',money(sum(a,'valuation')),'Current unit cost'],['Reorder',a.filter(r=>r.units<25).length,'Below 25 units'],['Surplus',a.filter(r=>r.units>180).length,'Above 180 units']])+'<article><input placeholder="Search product or city" aria-label="Search stock" oninput="searchStock()" id="term"> <select id="state" aria-label="Stock state" onchange="searchStock()"><option value="">All states</option><option>Reorder</option><option>Surplus</option><option>Healthy</option></select></article><div id=items></div>';searchStock()
 }else if(i===2)view.innerHTML=cards([['Suppliers',v.length,'Active partners'],['Shipments',num(t.orders),'One per order'],['Delayed',num(sum(v,'late')),'After promised date'],['Freight',money(sum(v,'freight')),'Shipping costs']])+grid('Delivery reliability',v)
 else if(i===3){
 let all=sum(j,'loaded')+sum(j,'rejected');
 view.innerHTML=cards([['Loaded',num(sum(j,'loaded')),'New orders'],['Quality',all?(100*sum(j,'loaded')/all).toFixed(2)+'%':'—','Excludes duplicates'],['Rejected',num(sum(j,'rejected')),'Invalid records'],['Failures',j.filter(x=>x.status!='Complete').length,'Rolled back']])+`<article><h2>Load orders</h2><p>Simulate one new day of orders and inventory, or import completed orders. Existing order IDs are skipped. CSV and API imports leave inventory unchanged.</p><div class=row><button class=primary onclick="loadBatch('demo')">＋ Simulate next day</button><input type=file id=file accept=".csv" aria-label="CSV orders"><button onclick="loadBatch('csv')">Import CSV</button><button onclick="loadBatch('api')">Sync API</button></div><p><a href="/static/example.csv" download>Download sample CSV</a> · Maximum 3 MB</p></article>`+grid('Execution history',j)+grid('All rejection reasons',d.errors)
 }else askPage();
 if(i===3&&d.read_only){
  const loader=view.querySelector('#file')?.closest('article');
  if(loader)loader.innerHTML='<h2>Pipeline demonstration</h2><p>This public portfolio demo shows generated orders, validation results and execution history. Imports, API sync and simulations are available when you run the project locally.</p><a href="/static/example.csv" download>Download sample input CSV</a>';
 }
 if(i===1)inventoryPanel(a);if(i===2)supplierPanel(v);if(i===3)jobPanel(j);
}
function searchStock(){let s=$('#term').value.toLowerCase();sets=[];$('#items').innerHTML=grid('Warehouse stock',data.inventory.filter(r=>(!$('#state').value||r.state===$('#state').value)&&(r.city+r.name).toLowerCase().includes(s)))}
async function post(url,body){
 let r=await fetch(url,{method:'POST',headers:{'X-SC':'1'},body});if(!r.ok)throw Error(r.status===413?'File exceeds 3 MB':await r.text());return r.json()
}
async function loadBatch(mode){
 let f=$('#file').files[0];if(mode==='csv'&&!f){note.textContent='Select a CSV file first';return}
 let buttons=view.querySelectorAll('button');buttons.forEach(b=>b.disabled=true);note.textContent='Loading…';
 try{let r=await post('/load?mode='+mode,mode==='csv'?f:'');await refresh();note.textContent=`Loaded ${r.loaded} · Skipped ${r.duplicates} duplicates · Rejected ${r.rejected}`}
 catch(e){note.textContent=e.message}finally{buttons.forEach(b=>b.disabled=false)}
}
refresh()

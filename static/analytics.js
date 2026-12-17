let plots=[],metric='revenue';
function clearCharts(){plots.forEach(p=>p.dispose());plots=[]}
window.addEventListener('resize',()=>plots.forEach(p=>p.resize()));
function draw(id,options,click){
 const el=document.getElementById(id);
 const g=echarts.getInstanceByDom(el)||echarts.init(el);
 if(!plots.includes(g))plots.push(g);
 g.setOption({animationDuration:350,color:colors,textStyle:{fontFamily:'Arial',color:'#475f73'},tooltip:{confine:true},...options},true);
 g.off('click');if(click)g.on('click',click);
 return g
}
function bars(id,labels,values,color,click){
 draw(id,{grid:{left:4,right:52,top:5,bottom:4,containLabel:true},xAxis:{type:'value',show:false},yAxis:{type:'category',inverse:true,data:labels,axisLine:{show:false},axisTick:{show:false},axisLabel:{interval:0}},series:[{type:'bar',barMaxWidth:23,data:values,label:{show:true,position:'right'},itemStyle:{color,borderRadius:[0,6,6,0]}}]},click)
}
const money=x=>Math.abs(x)>=1e7?'₹'+(x/1e7).toFixed(2)+' Cr':Math.abs(x)>=1e5?'₹'+(x/1e5).toFixed(2)+' L':cash(x);
function change(k){
 let a=data.total[k],b=data.previous[k];
 if(data.previous.coverage!==data.days||data.daily.length!==data.days||a==null||b==null||(!b&&k!=='punctual'))return 'No full comparison';
 let pct=k==='punctual'?a-b:100*(a-b)/Math.abs(b);
 return '<b class="'+(pct<0?'down':'up')+'">'+(pct>0?'+':'')+pct.toFixed(1)+(k==='punctual'?' pts':'%')+'</b> vs prior '+data.days+' days'
}
function insight(label,summary,action,button=''){
 return '<article class="brief"><div><small>'+label+'</small><h2>'+summary+'</h2><div>'+action+'</div></div>'+button+'</article>'
}
function trend(){
 let rows=data.daily,k=metric,fmt=k==='orders'?num:k==='punctual'?x=>x+'%':money;
 let read=i=>{
  let r=rows[i];if(!r)return;
  $('#reading').textContent=r.day+'   ·   '+cash(r.revenue)+' in sales   ·   '+num(r.orders)+' orders   ·   '+r.punctual+'% on time';
 };
 draw('plot',{tooltip:{trigger:'axis',confine:true,valueFormatter:x=>k==='revenue'||k==='profit'?cash(x):fmt(x)},
 grid:{left:8,right:20,top:20,bottom:55,containLabel:true},
 xAxis:{type:'category',boundaryGap:false,data:rows.map(r=>r.day),axisLabel:{formatter:v=>v.slice(5),hideOverlap:true}},
 yAxis:{type:'value',scale:true,axisLabel:{formatter:fmt},splitLine:{lineStyle:{color:'#e7edf2'}}},
 dataZoom:[{type:'slider',height:20,bottom:5,brushSelect:false,borderColor:'#e7edf2',fillerColor:'#10867322'}],
 series:[{name:$('#metric').selectedOptions[0].text,type:'line',showSymbol:rows.length<15,symbolSize:8,data:rows.map(r=>r[k]),lineStyle:{width:2.5},areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#17a48d55'},{offset:1,color:'#17a48d04'}])}}]},p=>read(p.dataIndex));
 read(rows.length-1)
}
function overview(d,t){
 const lead=d.categories[0],late=[...d.vendors].sort((a,b)=>b.late-a.late)[0];
 if(!lead){view.innerHTML='<article>No orders for these filters. Try another warehouse.</article>';return}
 const margin=(100*t.profit/t.revenue).toFixed(1);
 view.innerHTML=cards([['Revenue',money(t.revenue),change('revenue')],['Contribution',money(t.profit),change('profit')],['Orders',num(t.orders),change('orders')],['On-time delivery',t.punctual+'%',change('punctual')]])+
 insight('Period summary',lead.category+' accounts for '+(100*lead.revenue/t.revenue).toFixed(1)+'% of sales.',
 'Each ₹100 sold leaves ₹'+margin+' after product and shipping costs, before overheads. '+(late.late?late.vendor+' had the most late deliveries ('+num(late.late)+'). Compare its delay rate with other suppliers before changing order volumes.':'All deliveries arrived on time.'),'<button onclick="show(2)">Review suppliers →</button>')+
 '<div class="split"><article><div class=row><h2>Daily performance</h2><select id=metric aria-label="Daily measure" onchange="metric=this.value;trend()"><option value=revenue>Revenue</option><option value=profit>Contribution</option><option value=orders>Orders</option><option value=punctual>On time</option></select></div><div class=plot id=plot></div><small id=reading></small></article><article><h2>Sales mix</h2><small>Select a slice to see products below.</small><div class=plot id=mix></div></article></div>'+
 '<article class=row><label>Product category &nbsp;<select id=category onchange="productList()"><option value="">All categories</option>'+d.categories.map(c=>'<option>'+c.category+'</option>').join('')+'</select></label><small id=share></small></article><div id=products></div>'+grid('Warehouse performance',d.hubs)+grid('Daily totals',d.daily);
 $('#metric').value=metric;trend();
 draw('mix',{legend:{bottom:0,icon:'circle'},tooltip:{confine:true,formatter:p=>p.name+' · '+cash(p.value)+' ('+p.percent+'%)'},series:[{type:'pie',center:['50%','42%'],radius:['43%','69%'],label:{show:false},itemStyle:{borderColor:'#fff',borderWidth:3,borderRadius:6},data:d.categories.map(r=>({name:r.category,value:r.revenue}))}]},p=>{$('#category').value=p.name;productList();$('#category').scrollIntoView({block:'center',behavior:'smooth'})});
 productList()
}
function productList(){
 const c=$('#category').value,rows=data.products.filter(p=>!c||p.category===c);
 $('#share').textContent=rows.length+' products · '+cash(rows.reduce((a,r)=>a+r.revenue,0))+' revenue';
 sets.length=2;$('#products').innerHTML=grid(c||'All products',rows)
}
function inventoryPanel(rows){
 let risk=rows.filter(r=>r.cover_days!=null&&r.cover_days<7).sort((a,b)=>a.cover_days-b.cover_days||b.sold_30d-a.sold_30d),r=risk[0];
 let donor=r&&rows.filter(x=>x.name===r.name&&x.city!==r.city&&x.units>180&&x.cover_days>14).sort((a,b)=>b.units-a.units)[0];
 let hint=donor?' Check whether '+donor.city+' can transfer units. It holds '+donor.units+' units of this product ('+donor.cover_days+' days of cover).':'';
 let states=['Reorder','Healthy','Surplus'];
 view.children[0].insertAdjacentHTML('afterend',insight('Inventory planning',risk.length+' product locations have less than a week of stock at recent sales rates.',r?'Check '+r.name+' in '+r.city+' first. '+r.units+' units remain after '+r.sold_30d+' units sold over 30 days. Verify inbound stock and lead times before ordering.'+hint:'Review new receipts and slow-moving items.')+
 '<article><h2>Stock levels by product location</h2><small>Select a bar to filter the table. Cover days = units on hand ÷ average daily sales over 30 days. Blank means no sales. Stock is simulated independently.</small><div class=short id=stockplot></div></article>');
 bars('stockplot',states,states.map(s=>rows.filter(r=>r.state===s).length),'#137c75',p=>{$('#state').value=p.name;searchStock()})
}
function supplierPanel(v){
 if(!v.length)return;
 const worst=v.at(-1);
 view.children[0].insertAdjacentHTML('afterend',insight('Delivery review',worst.vendor+' has the lowest on-time rate at '+worst.punctual+'%.',num(worst.late)+' of '+num(worst.shipments)+' shipments arrived late. Review the warehouse breakdown to see where delays concentrate.')+
 '<article><h2>Late deliveries by supplier</h2><small>Select a bar for the warehouse breakdown. Longer bars mean more delayed shipments.</small><div id=late class=plot></div><select aria-label="Supplier breakdown" id=supplier onchange="breakdown()">'+v.map(x=>'<option>'+x.vendor+'</option>').join('')+'</select><div id=lanes></div></article>');
 bars('late',v.map(x=>x.vendor),v.map(x=>x.late),'#d88339',p=>{$('#supplier').value=p.name;breakdown()});
 $('#supplier').value=worst.vendor;breakdown()
}
function breakdown(){
 let rows=data.lanes.filter(x=>x.vendor===$('#supplier').value);
 $('#lanes').innerHTML='<p>'+rows[0].city+' recorded '+rows[0].late+' late deliveries out of '+rows[0].shipments+'. Check dispatch and carrier records for this route.</p>'+table(rows)
}
function jobPanel(j){
 if(!j.length)return;
 let last=j[0];
 view.children[0].insertAdjacentHTML('afterend',insight('Latest run',esc(last.status)+' · '+num(last.loaded)+' new orders',last.status!=='Complete'?'Inspect the server logs before retrying.':last.source==='demo'?'The generator deliberately adds one invalid record per day to demonstrate rejection handling. These rows never enter sales totals.':'Check rejected rows against the input format. Duplicate IDs are skipped.')+'<article><h2>Orders processed per run</h2><div id=runs class=short></div></article>');
 let recent=j.slice(0,10).reverse();
 draw('runs',{tooltip:{trigger:'axis',confine:true},legend:{top:0},grid:{left:5,right:12,bottom:0,top:40,containLabel:true},xAxis:{type:'category',data:recent.map((r,i)=>r.source+' '+(i+1))},yAxis:{type:'value'},series:['loaded','rejected','duplicates'].map(k=>({name:k,type:'bar',data:recent.map(r=>r[k])}))})
}

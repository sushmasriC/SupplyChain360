/* Ask 360 uses trusted report metadata, server-side SQL, and the existing charts/table helpers. */
let askSerial=0, askReport=null;
const questions=[
 ['Lowest stock','Which warehouse has the lowest stock?'],
 ['Supplier delays','Which supplier has the highest average delivery delay?'],
 ['Most late shipments','Which supplier has the most late shipments?'],
 ['City revenue','Which city has the highest revenue?'],
 ['Last month revenue','What was our revenue last month?'],
 ['Top products','Which products sold the most units?']
];
function askPage(){
 askReport=null;
 view.innerHTML=`<article class="ask-entry">
 <div class="row"><h2>Explore your warehouse</h2><span class="mode">${data.ai?'Gemini configured':'Offline reports'}</span></div>
 <form class="ask-form"><input required maxlength="500" placeholder="e.g. Which warehouse has the lowest stock?" aria-label="Business question"><button class="primary" type="submit">Ask 360 <span aria-hidden="true">→</span></button></form>
 <p>Choose a supported report or phrase the same question in your own words. Reports cover all warehouses. Your dashboard filters do not apply here.</p>
 <div class="ask-prompts">${questions.map(([label,q],i)=>`<button type="button" data-prompt="${i}" aria-label="${esc(label)}">${esc(label)}</button>`).join('')}</div>
 </article><div id="result" aria-live="polite"><article class="ask-empty"><h2>What would you like to investigate?</h2><p>Select a question to see a business summary, interactive results and the SQL used to calculate them.</p></article></div>`;
 $('form').onsubmit=e=>{e.preventDefault();ask($('form input').value)};
 view.querySelectorAll('[data-prompt]').forEach(b=>b.onclick=()=>ask(questions[Number(b.dataset.prompt)][1]));
}
function reportValue(x,unit,short=false){
 if(x===null||x===undefined)return '—';
 if(unit==='inr')return short?money(x):cash(x);
 if(unit==='percent')return num(x)+'%';
 if(unit==='days')return num(x)+(short?'':' days');
 return num(x)+(unit==='units'&&!short?' units':'');
}
function reportPlot(){
 const r=askReport;
 if(!r||!r.rows.length)return;
 const m=r.chart.metrics[$('#ask-metric').value],labels=r.rows.map(x=>x[r.chart.label_key]);
 const pairs=r.rows.map((x,i)=>({value:x[m.key],itemStyle:{color:i===0?'#087e70':'#88b6b3',borderRadius:[0,4,4,0]}}));
 const update=i=>{
  const row=r.rows[i];if(!row)return;
  $('#ask-chart-detail').textContent=row[r.chart.label_key]+' · '+m.label+': '+reportValue(row[m.key],m.unit);
  document.querySelectorAll('#answer-table tbody tr').forEach((tr,j)=>tr.classList.toggle('report-highlight',i===j));
 };
 const isLong=labels.some(x=>String(x).length>16);
 draw('ask-plot',{
  grid:{left:5,right:20,top:12,bottom:10,containLabel:true},
  tooltip:{trigger:'axis',axisPointer:{type:'shadow'},confine:true,formatter:p=>esc(p[0].name)+'<br>'+esc(m.label)+': '+esc(reportValue(p[0].value,m.unit))},
  xAxis:{type:'value',splitNumber:4,axisLabel:{formatter:v=>reportValue(v,m.unit,true),hideOverlap:true},splitLine:{lineStyle:{color:'#e7edf2'}}},
  yAxis:{type:'category',inverse:true,data:labels,axisLabel:{interval:0,width:isLong?98:105,overflow:'truncate',fontSize:11},axisLine:{show:false},axisTick:{show:false}},
  series:[{name:m.label,type:'bar',barMaxWidth:32,data:pairs}]
 },p=>update(p.dataIndex));
 update(0);
}
function renderReport(r,q){
 askReport=r;
 const chart=r.rows.length?`<article class="ask-chart-card"><div class="row"><h2>Report comparison</h2><select id="ask-metric" aria-label="Report metric">${r.chart.metrics.map((m,i)=>`<option value="${i}">${esc(m.label)}</option>`).join('')}</select></div><small>Hover for details. Select a bar to highlight its matching table row.</small><div id="ask-plot" role="img" aria-label="Bar chart of report results" style="height:${Math.max(208,Math.min(430,64+r.rows.length*32))}px"></div><div id="ask-chart-detail" class="chart-detail"></div></article>`:'';
 const tableId=sets.push({title:'Ask 360 '+r.title,rows:r.rows})-1;
 $('#result').innerHTML=`<div class="row report-heading"><div><h2>${esc(r.title)}</h2><small>${esc(r.scope)}</small></div><span class="mode">${esc(r.engine)}</span></div>
 <div class="ask-answer-grid">
 <article class="ask-answer"><small class="answer-label">${esc(r.context)}</small><h2 id="answer-headline">${esc(r.headline)}</h2><div id="answer-value">${esc(r.value)}</div><p>${esc(r.summary)}</p>
 <div class="action-note"><b>Recommended next step</b><p>${esc(r.recommendation)}</p></div>
 </article>${chart}</div>
 ${r.ai_note?`<article class="ai-interpretation"><h2>Gemini interpretation</h2><p>${esc(r.ai_note)}</p><small>Check generated text against the reported values.</small></article>`:''}
 <article id="answer-table"><div class="row"><div><h2>Detailed results</h2><small>${num(r.rows.length)} records · ${esc(r.title)}</small></div><button onclick="downloadSet(${tableId})" ${r.rows.length?'':'disabled'}>↓ CSV</button></div><div class="answer-table-wrap">${table(r.rows)}</div></article>
 <article class="sql-card"><details id="sql-details"><summary><span>View SQL query</span><small>Technical details</small></summary><p>Read-only SQL used to calculate this report. The same query powers the result table.</p><button id="copy-sql">Copy SQL</button> <small id="copy-status" role="status"></small><pre id="ask-sql">${esc(r.sql)}</pre></details></article>`;
 if(r.rows.length){
  $('#ask-metric').onchange=reportPlot;
  reportPlot();
 }
 $('#copy-sql').onclick=async()=>{
  try{await navigator.clipboard.writeText(r.sql);$('#copy-status').textContent='Copied';}
  catch(e){const range=document.createRange();range.selectNodeContents($('#ask-sql'));const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);$('#copy-status').textContent='SQL selected. Press Ctrl+C to copy.';}
 };
}
async function ask(q){
 q=q.trim();
 if(!q)return;
 const target=$('#result'),id=++askSerial;
 $('form input').value=q;
 clearCharts();sets=[];askReport=null;
 target.innerHTML='<article role="status" class="ask-empty"><div class="ask-spinner"></div><h2>Running your report…</h2><p>Reading the warehouse and calculating results.</p></article>';
 try{
  const r=await post('/ask',q);
  if(id!==askSerial||!target.isConnected)return;
  renderReport(r,q);
 }catch(e){
  if(id!==askSerial||!target.isConnected)return;
  target.innerHTML='<article class="ask-empty"><h2>Unable to show this report</h2><p>'+esc(e.message)+'</p></article>';
 }
}

"""Trusted read-only reports and deterministic explanations for Ask 360."""
import re
from datetime import date, timedelta

SUPPLIER = """select vendor, count(*) as shipments,
       sum(delay>0) as late_shipments,
       round(100.0*avg(delay>0),1) as late_rate_pct,
       round(avg(delay),2) as average_delay_days
from sales
group by vendor
order by {sort}, vendor"""

plans = {
    'supplier': SUPPLIER.format(sort='average_delay_days desc'),
    'supplier_count': SUPPLIER.format(sort='late_shipments desc'),
    'stock': """select city, sum(units) as units
from stock
where day=(select max(day) from stock)
group by city
order by units, city""",
    'revenue': """select city, sum(revenue) as revenue_inr, sum(profit) as profit_inr
from sales
group by city
order by revenue_inr desc, city""",
    'month': """select substr(day,1,7) as month, sum(revenue) as revenue_inr,
       sum(profit) as profit_inr, count(*) as orders
from sales
where substr(day,1,7)=strftime('%Y-%m',(select max(day) from sales),'start of month','-1 month')
group by month""",
    'product': """select name, sum(qty) as units, sum(revenue) as revenue_inr
from sales
group by name
order by units desc, name
limit 10"""
}

def match(question):
    """Route supported questions to fixed reports. The visible report scope is authoritative."""
    q=question.casefold()
    if re.search(r'last month|previous month',q): return 'month'
    if re.search(r'\b(stock|inventory)\b',q): return 'stock'
    if re.search(r'\b(supplier|suppliers|delay|delays|vendor|vendors|late|delivery)\b',q):
        return 'supplier_count' if re.search(r'\b(most|number|count)\b',q) and re.search(r'\b(late|delayed)\b',q) else 'supplier'
    if re.search(r'\b(product|products|selling)\b',q): return 'product'
    if re.search(r'\b(revenue|sales|profit)\b',q): return 'revenue'
    return None

def format_inr(x):
    # Indian digit grouping, kept as text to prevent precision loss in the display.
    n=str(abs(int(x)))
    tail=n[-3:]
    head=n[:-3]
    chunks=[]
    while head:
        chunks.insert(0,head[-2:])
        head=head[:-2]
    return ('−' if x<0 else '')+'₹'+','.join(chunks+[tail])

def metric(key,label,unit):
    return {'key':key,'label':label,'unit':unit}

CONFIG={
    'stock': ('Lowest stock by warehouse','city',[metric('units','Units on hand','units')]),
    'supplier': ('Supplier delays by average days','vendor',[metric('average_delay_days','Average delay','days'),metric('late_shipments','Late shipments','count'),metric('late_rate_pct','Late delivery rate','percent')]),
    'supplier_count': ('Suppliers by late shipment count','vendor',[metric('late_shipments','Late shipments','count'),metric('average_delay_days','Average delay','days'),metric('late_rate_pct','Late delivery rate','percent')]),
    'revenue': ('Revenue by warehouse','city',[metric('revenue_inr','Revenue','inr'),metric('profit_inr','Contribution','inr')]),
    'month': ('Previous calendar month','month',[metric('revenue_inr','Revenue','inr'),metric('profit_inr','Contribution','inr'),metric('orders','Orders','count')]),
    'product': ('Top 10 products by units sold','name',[metric('units','Units sold','units'),metric('revenue_inr','Revenue','inr')])
}

def describe(key,rows,first_day,last_day,stock_day):
    title,label,metrics=CONFIG[key]
    scope=f'All warehouses · {first_day} to {last_day}' if first_day and last_day else 'All warehouses · no recorded orders'
    if key=='stock':scope=f'All warehouses · inventory snapshot {stock_day or "unavailable"}'
    if key=='month' and last_day:
        last=date.fromisoformat(last_day).replace(day=1)-timedelta(days=1)
        scope=f'All warehouses · {last:%B %Y} · relative to latest order date'
    result=dict(title=title,scope=scope,chart={'label_key':label,'metrics':metrics},
                headline='No matching records',value='—',summary='There are no rows available for this report.',
                recommendation='Load a batch of data and run this report again.',context='No records')
    if not rows:return result
    a=rows[0]
    if key=='stock':
        total=sum(r['units'] for r in rows)
        share=100*a['units']/total if total else 0
        ties=sum(r['units']==a['units'] for r in rows)
        ranking='is tied for the lowest' if ties>1 else 'has the lowest'
        result.update(headline=a['city'],value=f"{a['units']:,} units",
            summary=f"{a['city']} {ranking} total stock across {len(rows)} warehouses, holding {share:.1f}% of the {total:,} units in this snapshot." if total else 'All reported warehouses have zero units.',
            recommendation=f"Review product-level demand, days of cover and inbound shipments in {a['city']}. A low total alone does not establish a shortage.",
            context='Inventory snapshot')
    elif key.startswith('supplier'):
        count=key=='supplier_count'
        result.update(headline=a['vendor'],value=f"{a['late_shipments']:,} shipments" if count else f"{a['average_delay_days']:.2f} days",
            summary=f"{a['vendor']} ranks first by {'late shipment count' if count else 'average delay across all shipments, including on-time shipments (zero days)'}. {a['late_shipments']:,} of its {a['shipments']:,} shipments were late ({a['late_rate_pct']:.1f}%).",
            recommendation='Compare delay rates and shipment volumes, then inspect warehouse routes and dispatch records before changing suppliers.',
            context='Highest late count' if count else 'Highest average delay')
    elif key=='revenue':
        total=sum(r['revenue_inr'] for r in rows)
        share=100*a['revenue_inr']/total if total else 0
        result.update(headline=a['city'],value=format_inr(a['revenue_inr']),
            summary=f"{a['city']} leads revenue with {share:.1f}% of recorded sales across {len(rows)} warehouses. Its contribution after product and freight costs is {format_inr(a['profit_inr'])}.",
            recommendation='Compare contribution margins and order volumes before increasing inventory. Revenue alone does not measure profitability.',
            context='Highest revenue')
    elif key=='month':
        margin=100*a['profit_inr']/a['revenue_inr'] if a['revenue_inr'] else 0
        month=date.fromisoformat(a['month']+'-01').strftime('%B %Y')
        result.update(headline=month,value=format_inr(a['revenue_inr']),
            summary=f"The warehouse recorded {a['orders']:,} orders in {month}, with {format_inr(a['profit_inr'])} contribution after product and freight costs ({margin:.1f}% of revenue).",
            recommendation='Check whether the entire month is covered. Use the Overview period comparison and review categories and delivery performance to investigate changes.',
            context='Monthly revenue')
    else:
        result.update(headline=a['name'],value=f"{a['units']:,} units",
            summary=f"{a['name']} leads the top {len(rows)} products by recorded units sold, with {format_inr(a['revenue_inr'])} in revenue.",
            recommendation='Review current stock cover and recent demand before replenishing this product. Historical unit sales do not guarantee future demand.',
            context='Best-selling product by units')
    return result

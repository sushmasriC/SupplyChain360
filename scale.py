"""Generate a larger reproducible demo in a dedicated, empty directory."""
import os,sys
from pathlib import Path
target=Path('benchmark').resolve()
if target.exists():raise SystemExit('benchmark already exists. Move it before another run.')
os.environ['SC_DATA']=str(target)
import pipeline as p
p.setup()
with p.closing(p.db()) as c:
    for j in range(100):
        day=p.dt.date.today()-p.dt.timedelta(days=99-j)
        with c:
            rows=list(p.source(day,10000))
            path=target/'raw'/str(day)
            path.mkdir(parents=True)
            (path/'batch.jsonl').write_text(''.join(p.json.dumps(r)+'\n' for r in rows))
            start=p.time.monotonic()
            counts=p.load(c,rows)
            c.execute("insert into runs values(current_timestamp,'scale',?,?,?,?,'Complete')",(*counts,p.time.monotonic()-start))
            c.executemany('insert into fact_inventory values(?,?,?,?)',((str(day),w,k,(k*13+w*37+j)%221) for w in range(1,7) for k in range(1,61)))
        print(j+1,'/ 100')

"""Run once per day after the upstream batch is ready."""
import time, logging
from pipeline import run,setup
setup()
while True:
    try:run('api')
    except Exception:logging.exception('Scheduled import failed')
    time.sleep(86400)

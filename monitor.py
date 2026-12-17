import streamlit as st
import pandas as pd
import numpy as np
from pipeline import init,db,closing
st.set_page_config(page_title='SupplyChain 360',layout='wide')
init()
st.title('SupplyChain 360 · Pipeline health')
with closing(db()) as c:
    jobs=pd.read_sql_query('select * from runs order by rowid desc limit 100',c)
    daily=pd.read_sql_query('select day,sum(revenue) revenue,sum(profit) profit from sales group by day order by day',c)
if not jobs.empty:
    a,b,d=st.columns(3)
    a.metric('Loaded',int(jobs.loaded.sum()))
    b.metric('Rejected',int(jobs.rejected.sum()))
    d.metric('P95 duration',f'{np.percentile(jobs.seconds,95):.2f} s')
    st.line_chart(daily.set_index('day'))
    st.dataframe(jobs)
    st.download_button('Download run logs',jobs.to_csv(index=False),'runs.csv')
else:st.info('Run the initial load first.')

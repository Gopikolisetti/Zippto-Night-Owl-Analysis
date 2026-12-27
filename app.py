import streamlit as st
import pandas as pd
st.set_page_config(page_title='Zippto | Night Owl',layout='wide')
st.title('Night Owl  /  Zippto')
st.caption('28 Sep – 22 Nov 2026   •   IST   •   INR   •   Week 1 starts 28 September')
@st.cache_data
def load():return pd.read_parquet('metrics.parquet')
x=load()
for k,name in zip(['city','band','week','arm','store_id'],['City','Hour band','Launch week','Assignment','Store']):
 v=st.sidebar.multiselect(name,sorted(x[k].unique()))
 if v:x=x[x[k].isin(v)]
if not x.orders.sum():st.warning('No deliveries. Clear one filter.');st.stop()
def summary(x):
 n=x.orders.sum();return pd.Series({'Orders':n,'GMV':x.gmv.sum(),'AOV':x.gmv.sum()/n,'CM/order':x.cm.sum()/n,'Repeat %':100*x.customer_id.value_counts().ge(2).mean(),'On time %':100*x.ontime.sum()/n})
m=summary(x)
for col,(k,v) in zip(st.columns(6),m.items()):col.metric(k,f'{v:,.0f}' if k in ['Orders','GMV'] else f'{v:,.2f}')
st.caption('Repeat measures buyers with at least two deliveries within the filters. Night covers 00:00 through 03:59. Store costs retain their original allocation.')
metric=st.selectbox('Weekly trend',list(m.index),index=3)
st.line_chart(x.groupby(['week','band']).apply(summary,include_groups=False)[metric].unstack())
st.subheader('City and store breakdown')
detail=x.groupby(['city','store_id','band']).apply(summary,include_groups=False).round(2)
st.dataframe(detail,use_container_width=True)
st.download_button('Download breakdown',detail.to_csv(),'stores.csv')
if q:=st.chat_input('Ask about margin, orders, GMV, AOV, repeat or on time within these filters'):
 key=next((k for s,k in [('margin','CM/order'),('repeat','Repeat %'),('on time','On time %'),('aov','AOV'),('gmv','GMV'),('orders','Orders')] if s in q.lower()),None)
 st.write(f'{key} = {m[key]:,.2f}' if key else 'Choose one of the six metrics and set the sidebar filters.')

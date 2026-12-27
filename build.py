import pandas as pd,numpy as np,duckdb,json,sys
from pathlib import Path
from scipy import stats
p=Path(sys.argv[1] if len(sys.argv)>1 else 'raw')
read=lambda n:pd.read_csv(p/(n+'.csv'))
o=read('orders'); s=read('stores').set_index('store_id'); a=read('experiment_assignment').set_index('customer_id'); c=json.load(open(p/'cost_sheet.json'))
assert a.index.is_unique and set(a.index)==set(read('customers').customer_id)
utc=o.created_at.str.endswith('Z')
assert utc.equals(o.source_system.eq('legacy_pos'))
t=pd.to_datetime(o.created_at,format='mixed',utc=True).dt.tz_localize(None)+pd.to_timedelta(utc.astype(int)*330,unit='m')
city=o.store_id.map(s.city)
audit={'raw_rows':len(o),'utc_rows':int(utc.sum()),'city_changes':int((o.city!=city).sum()),'exact_copies':int(o.duplicated().sum()),'duplicates':int(o.order_id.duplicated().sum())}
o=o.assign(city=city,t=t).drop(columns=['created_at','source_system']).drop_duplicates()
print(audit,len(o),o.order_id.duplicated().sum(),flush=True)
assert o.order_id.is_unique
audit['unique_rows']=len(o);audit['tests']=int(o.is_test.sum());o=o[~o.is_test]
audit['cancelled']=int(o.status.eq('CANCELLED').sum())
r=o[o.status=='REFUNDED'];audit['refund_rows']=len(r)
r=(-r.gmv).groupby(r.order_id.str.removesuffix('-R')).sum()
d=o[o.status=='DELIVERED'].copy()
audit['unmatched_refunds']=int((~r.index.isin(d.order_id)).sum())
d['refund']=d.order_id.map(r).fillna(0)
launch=pd.Timestamp('2026-09-28')
d['week']=(d.t-launch).dt.days//7+1
d['hour']=d.t.dt.hour;d['band']=np.where(d.hour<4,'Night','Day')
d['arm']=d.customer_id.map(a.experiment_group)
d['ontime']=(d.delivered_minutes<=d.promised_minutes).astype(int)
d['revenue']=c['gross_margin_on_goods']*(d.gmv-d.discount)+d.delivery_fee
d['rider']=d.hour.map(read('cost_rider_by_hour').set_index('hour').rider_cost_per_order)
d['pack']=c['packaging_cost_per_order'];d['date']=d.t.dt.normalize()
x=d[d.week>0].copy();n=x[x.band=='Night']
cost=c['night_store_cost_per_store_per_night_inr']
calendar=pd.MultiIndex.from_product([s.index[s.night_enabled],pd.date_range(launch,x.date.max())],names=['store_id','date'])
counts=n.groupby(['store_id','date']).size()
assert counts.index.isin(calendar).all()
empty=calendar.difference(counts.index).to_frame(index=False)
audit['empty_nights']=len(empty)
x['fixed']=x.join((cost/counts).rename('charge'),on=['store_id','date']).charge.fillna(0).where(x.band=='Night',0)
x['cm']=x.revenue-x.rider-x.pack-x.fixed
x['orders']=1
assert not x[['arm','city','rider','delivered_minutes']].isna().any().any()
for arm in a.experiment_group.unique():
 z=empty.copy();z['city']=z.store_id.map(s.city);z['band']='Night';z['arm']=arm;z['week']=(z.date-launch).dt.days//7+1
 z['fixed']=cost*(a.experiment_group==arm).mean();z['cm']=-z.fixed;z['orders']=0
 x=pd.concat([x,z],ignore_index=True)
assert np.isclose(x.fixed.sum(),len(calendar)*cost)
x=x[['city','week','band','arm','store_id','customer_id','orders','gmv','refund','discount','revenue','rider','pack','fixed','cm','ontime']].fillna({'customer_id':'-'}).fillna(0)
x.to_parquet('metrics.parquet',index=False)
audit=pd.DataFrame([audit]);print(audit.T)
con=duckdb.connect()
for name,obj in [('audit',audit),('delivered',d),('launch_orders',x),('assigned',a.reset_index().rename(columns={'experiment_group':'arm'}))]:con.register(name,obj)
for i,q in enumerate(open('answers.sql').read().strip().split(';')):
 if not q.strip():continue
 out=con.sql(q).df();print(i+1,out.to_string(index=False))
 with open('answers.md','w' if i==0 else 'a') as f:f.write(f"## Q{i+1}\n\n| Answer | SQL |\n|---|---|\n| "+out.to_csv(index=False).strip().replace('\n','<br>')+' | <code>'+q.strip().replace('\n',' ').replace('<','&lt;')+'</code> |\n\n')
cols=['orders','gmv','discount','revenue','rider','pack','fixed','cm']
b=x.groupby(['city','band'])[cols].sum();b.iloc[:,1:]=b.iloc[:,1:].div(b.orders,axis=0);b.round(3).to_csv('economics.csv');print(b.to_string())
u=a.experiment_group.rename('arm').to_frame()
def volume(frame):return frame.groupby('customer_id').size().reindex(u.index,fill_value=0)
u['before']=volume(d[d.week<=0]);u['day']=volume(d[(d.week>0)&(d.band=='Day')])
u['night']=volume(n);u['converted']=(u.night>0).astype(float)
for k in ['gmv','cm','fixed']:u[k]=x[x.band=='Night'].groupby('customer_id')[k].sum().reindex(u.index,fill_value=0)
u['variable']=u.cm+u.fixed
for i in range(1,9):u[f'w{i}']=volume(n[n.week==i])
u['change']=u.iloc[:,-4:].mean(axis=1)-u.iloc[:,-8:-4].mean(axis=1)
groups=[u[u.arm==k] for k in ['control','free_delivery']]
print([len(v) for v in groups],stats.chisquare([len(v) for v in groups]).pvalue,stats.chi2_contingency(pd.crosstab(u.arm,read('customers').set_index('customer_id').city))[1])
rows=[]
for k in [*u.columns[1:],'AOV','per_buyer']:
 def estimate(v):
  y,z=(v.gmv,v.night) if k=='AOV' else (v.night,v.converted) if k=='per_buyer' else (v[k],1+v.night*0)
  m=y.sum()/z.sum();return m,(y-m*z).sem()/z.mean()
 (l,e),(h,f)=map(estimate,groups);se=np.hypot(e,f);delta=h-l
 rows.append([k,l,h,delta,delta-1.96*se,delta+1.96*se,2*stats.norm.sf(abs(delta/se))])
res=pd.DataFrame(rows,columns='metric control free diff low high p'.split());print(res.to_string(index=False));res.to_csv('experiment.csv',index=False)
print(u.groupby('converted')[['before','day']].mean(),x.groupby('band')[cols].sum().to_string())
weekly=n.groupby('week').size();print(weekly,weekly.tail(4).mean())

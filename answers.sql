select count(*) delivered_orders from delivered;
select city, round(sum(gmv-refund),2) net_gmv from launch_orders group by city order by net_gmv desc;
select 100*sum(orders) filter(band='Night')/sum(orders) night_pct from launch_orders;
select band,sum(gmv)/sum(orders) aov from launch_orders group by band;
select band,100*sum(ontime)/sum(orders) on_time_pct from launch_orders group by band;
select band,sum(cm)/sum(orders) cm_per_order from launch_orders group by band;
select city,sum(cm)/sum(orders) cm_per_order from launch_orders where band='Night' group by city order by cm_per_order limit 1;
select 100*avg((k>=2)::int) repeat_pct from (select customer_id,count(*) k from launch_orders where band='Night' and orders=1 group by customer_id);
select band,100*sum(refund)/sum(gmv) refund_pct from launch_orders group by band;
select duplicates from audit;
select utc_rows from audit;
with g as (select a.arm,count(o.customer_id)/count(distinct a.customer_id) rate from assigned a left join launch_orders o on a.customer_id=o.customer_id and o.band='Night' group by a.arm)
select *,100*(rate/max(rate) filter(arm='control') over()-1) lift_pct from g;

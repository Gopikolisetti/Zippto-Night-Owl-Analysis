## Q1

| Answer | SQL |
|---|---|
| delivered_orders<br>316981 | <code>select count(*) delivered_orders from delivered</code> |

## Q2

| Answer | SQL |
|---|---|
| city,net_gmv<br>Bengaluru,32123771.74<br>Mumbai,29164027.49<br>Gurugram,17017372.66<br>Hyderabad,16815852.52 | <code>select city, round(sum(gmv-refund),2) net_gmv from launch_orders group by city order by net_gmv desc</code> |

## Q3

| Answer | SQL |
|---|---|
| night_pct<br>16.890390615106547 | <code>select 100*sum(orders) filter(band='Night')/sum(orders) night_pct from launch_orders</code> |

## Q4

| Answer | SQL |
|---|---|
| band,aov<br>Day,575.3007707278587<br>Night,475.07597246362093 | <code>select band,sum(gmv)/sum(orders) aov from launch_orders group by band</code> |

## Q5

| Answer | SQL |
|---|---|
| band,on_time_pct<br>Day,66.58401612378188<br>Night,80.31216985311659 | <code>select band,100*sum(ontime)/sum(orders) on_time_pct from launch_orders group by band</code> |

## Q6

| Answer | SQL |
|---|---|
| band,cm_per_order<br>Day,97.17427785265602<br>Night,-21.52177451521642 | <code>select band,sum(cm)/sum(orders) cm_per_order from launch_orders group by band</code> |

## Q7

| Answer | SQL |
|---|---|
| city,cm_per_order<br>Hyderabad,-52.14308919185932 | <code>select city,sum(cm)/sum(orders) cm_per_order from launch_orders where band='Night' group by city order by cm_per_order limit 1</code> |

## Q8

| Answer | SQL |
|---|---|
| repeat_pct<br>85.71587867975022 | <code>select 100*avg((k>=2)::int) repeat_pct from (select customer_id,count(*) k from launch_orders where band='Night' and orders=1 group by customer_id)</code> |

## Q9

| Answer | SQL |
|---|---|
| band,refund_pct<br>Night,2.7187524107068204<br>Day,1.8103980846462842 | <code>select band,100*sum(refund)/sum(gmv) refund_pct from launch_orders group by band</code> |

## Q10

| Answer | SQL |
|---|---|
| duplicates<br>3702 | <code>select duplicates from audit</code> |

## Q11

| Answer | SQL |
|---|---|
| utc_rows<br>102224 | <code>select utc_rows from audit</code> |

## Q12

| Answer | SQL |
|---|---|
| arm,rate,lift_pct<br>control,0.6501291742416994,0.0<br>free_delivery,0.74670584889563,14.854997818945147 | <code>with g as (select a.arm,count(o.customer_id)/count(distinct a.customer_id) rate from assigned a left join launch_orders o on a.customer_id=o.customer_id and o.band='Night' group by a.arm) select *,100*(rate/max(rate) filter(arm='control') over()-1) lift_pct from g</code> |


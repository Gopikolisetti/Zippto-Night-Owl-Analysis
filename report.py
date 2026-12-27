from reportlab.pdfgen.canvas import Canvas
from textwrap import wrap
import pandas as pd
c=Canvas('Night_Owl.pdf',pagesize=(595,842))
def line(t,size=11,font='Helvetica',color='#20364A',step=17):
 global y
 c.setFillColor(color);c.setFont(font,size);assert y>32 and c.stringWidth(t,font,size)<515,t
 c.drawString(40,y,t);y-=step
def page(n,t):
 global y
 if n>1:c.showPage()
 y=795;line('ZIPPTO   /   NIGHT OWL                                         28 SEP - 22 NOV 2026      /      0'+str(n),10,'Helvetica-Bold','#00796B',43)
 line(t,23,'Helvetica-Bold',step=39)
def section(t,b):
 global y
 line(t,14,'Helvetica-Bold','#00796B',23)
 for l in wrap(b,92):line(l)
 y-=16
page(1,'CFO memo   /   Pause the blanket waiver')
section('Decision','Keep a paid pilot in Bengaluru and Mumbai. Test fewer open stores in Hyderabad and Gurugram before expanding. Review contribution and delivery times together after four weeks.')
section('1    Night delivery lost INR 631,513','Across 29,343 deliveries, each night order lost INR 21.52. Each day order earned INR 97.17. Nights accounted for 16.89% of deliveries, with smaller baskets and higher rider costs.')
section('2    Demand varies sharply by city','Bengaluru lost INR 1.77 per night order and Mumbai lost INR 9.41. Gurugram lost INR 50.65 and Hyderabad lost INR 52.14. All four paid for four stores every night.')
section('3    Extra orders did not cover the waiver','Free delivery lifted orders per assigned user by 14.85%, yet reduced contribution before store costs by INR 12.48 per assigned user. The order gap fell from 0.029 in week one to nearly zero in week eight.')
section('Risks and next test','The trial randomized fees. It cannot establish what would happen if stores closed. Consolidation could lengthen trips and lower the 80.31% night on-time rate. Randomize comparable store clusters and track total day plus night margin, missed orders and service levels.')
section('Decision threshold','At current prices and mix, each night order contributes INR 48.71 before store costs. A store needs about 48 deliveries per night to cover INR 2,300. The observed average was 32.75. Recalculate after changing fees or coverage.')
page(2,'How the order ledger works')
section('Cleaning audit   /   3 August to 22 November','Start with 340,249 records. Convert 102,224 UTC rows to IST by adding 5 hours 30 minutes. Keep the local clock on app rows. Replace 102,359 city labels using store IDs. These corrections overlap and remove no rows.')
section('One row per delivery','Remove 3,702 repeated rows after normalization, leaving 336,547 unique IDs. Remove 900 tests to reach 335,647, then exclude 8,661 cancellations to reach 326,986. Separate 10,005 refunds, leaving 316,981 deliveries. Strip the -R suffix and join refund amounts to the original order. All matched. A blank promo code does not exclude an order.')
section('Launch window','Keep 173,726 deliveries from 28 September onward. Use the placement time in IST. Midnight belongs to night and 04:00 belongs to day. A refund follows the original purchase date.')
section('Economics   /   INR per delivery','Revenue equals 22% of (GMV less discount) plus the delivery fee. Subtract the hourly rider rate, INR 7 packaging and the store allocation. The supplied revenue formula excludes refund adjustments. Refunds reduce net GMV and enter the refund rate separately.')
line('City       Band   Orders    AOV   Disc    Rev  Rider  Pack   Store     CM',10,'Courier-Bold')
for city,band,n,g,d,r,h,p,f,m in pd.read_csv('economics.csv').values:
 line(f'{city:10} {band:5} {n:7} {g:6.1f} {d:6.1f} {r:6.1f} {h:6.1f} {p:5.1f} {f:7.2f} {m:7.2f}',10,'Courier')
y-=16
section('Fixed-cost check','16 enabled stores x 56 nights x INR 2,300 = INR 2,060,800. Divide each store-night charge across its deliveries. The calendar check found zero empty store-nights. The code retains a separate expense if any occur.')
page(3,'What the fee experiment tells us')
section('Randomization checks','20,902 control and 21,098 free-delivery users. The 50/50 split test gave p=0.339, city balance p=0.492 and pre-launch order balance p=0.826. These checks reveal no clear imbalance. Include every assigned user, even those with zero orders.')
line('Outcome       Control     Free    Change      95% interval       p',10,'Courier-Bold')
for k,l,h,d,a,b,p in pd.read_csv('experiment.csv').values:
 if k in ['night','converted','AOV','cm','variable','per_buyer','day','change']:
  line(f'{k:12} {l:8.4f} {h:8.4f} {d:9.4f} [{a:8.4f},{b:8.4f}] {p:9.2g}',10,'Courier')
y-=15
section('Read the rows','Change is free minus control. Night and day count orders per assigned user. Converted means at least one night delivery. Conversion rose 0.35 percentage points, with a plausible range from -0.43 to +1.14 points. AOV barely changed. Orders per buyer are descriptive because the waiver can change who buys.')
section('How uncertainty was measured','Two-sided normal tests use independent user-level standard errors. AOV and orders per buyer use the delta method for ratios of totals. CM includes allocated fixed costs. Variable excludes them to estimate the effect with stores already open. Shared store costs make the allocated CM interval approximate.')
section('Novelty check','The change row compares average weekly orders in weeks 5-8 against weeks 1-4 within each user, then compares groups. The gap shrank by 0.0119 orders per user per week. This supports fading demand lift. The eight-week window cannot establish long-term retention.')
section('Day demand and four-week forecast','Night buyers averaged 3.439 daytime orders versus 3.437 for other users. This association gives little evidence of a daytime benefit. Under unchanged fees and coverage, the last four weeks average 3,570 orders. Forecast 3,570 each week from 23 November to 20 December, or 14,280 total. Eight weeks offer limited evidence on seasonality.')
c.save()

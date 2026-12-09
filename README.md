# Where the revenue actually comes from

A SQL analysis of two years of real transactions from a UK online giftware retailer.
1,037,013 sales lines, 39,520 orders, 5,852 identified customers, **£20.1M** in sales
between December 2009 and December 2011.

The question I started from: **if you could only keep 100 of these customers, which ones
would you keep, and how would you know when you were about to lose one?**

That breaks into three questions a commercial team actually asks:

1. How concentrated is revenue across the customer base?
2. Do new customers come back, and how quickly?
3. Which high-value customers have gone quiet, and what is that worth?

## Data

**Source:** UCI Machine Learning Repository, *Online Retail II*
([dataset page](https://archive.ics.uci.edu/dataset/502/online+retail+ii),
[DOI 10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D)) — every transaction of a
UK-based, registered non-store online retailer selling all-occasion giftware, from
1 Dec 2009 to 9 Dec 2011. 1,067,371 rows, 8 columns, unit prices in GBP. Licence: CC BY 4.0.

The raw file is not committed here. `python scripts/load_data.py` downloads it from UCI
and prepares the CSV; `data/README.md` documents the fields and the licence.

## Cleaning

The raw file is a working export, not an analysis-ready table. Rules applied once in
[`sql/01_clean_view.sql`](sql/01_clean_view.sql) and reused by every query:

| Rule | Rows affected |
| --- | --- |
| Cancellations (invoice starting with `C`) removed from sales, counted separately | 19,493 lines / 8,291 invoices |
| Quantity ≤ 0 removed (write-offs, damaged stock) | 22,950 lines |
| Price ≤ 0 removed (free items, manual corrections) | 6,207 lines |
| Non-merchandise codes removed (postage, carriage, discounts, bank charges, Amazon fees, manual adjustments, samples, gift vouchers, test products) | 5,916 lines |

The rules overlap (a cancelled line can also have a negative quantity), so the combined effect is **30,358 rows removed** and 1,037,013 sales lines kept. Cancellations in the same period are worth
**£1.53M, or 7.6% of sales**, and they are reported separately rather than netted out.

One limitation matters for everything below: **13.4% of revenue (£2.69M) sits on orders
with no customer ID** (guest checkouts and manual entries). Those orders count in the
revenue totals but cannot be attributed to a customer, so every customer-level number in
this analysis is calculated on the £17.4M that can be attributed, and says so.

## Results

### 1. Revenue is extremely concentrated

![Revenue concentration by customer percentile](https://github.com/user-attachments/assets/59b42ea0-0c80-4ab9-b015-2b5431f2a730)

| Customer group | Customers | Share of revenue |
| --- | --- | --- |
| Top 1% | 59 | **32.1%** |
| Top 5% | 295 | 52.1% |
| Top 10% | 590 | 64.0% |
| Top 20% | 1,180 | 77.3% |

59 customers produce almost a third of revenue. The top 1% here are not just good
customers: several are wholesalers placing 145 to 373 orders over the two years, so the
concentration is partly a business-model feature, not only a loyalty effect. It still
means that losing a handful of accounts is a revenue event, and that a customer-count
target ("we grew customers 5%") says nothing about revenue.

### 2. Most customers never come back, and the ones who do carry the business

![One-time vs repeat buyers](charts/04_repeat_vs_onetime.png)

- 27.6% of identified customers bought exactly once, and produced **3.2%** of revenue.
- The 72.3% who bought two or more times produced **96.8%** of revenue, at an average
  lifetime value of £3,985 against £348 for one-time buyers.

![Cohort retention](https://github.com/user-attachments/assets/b9f27465-d581-4b92-bbd4-97a04668961b)

Cohort retention (grouping customers by the month of their first order) shows the same
thing from the other side: on average only **21% of a month's new customers order again
in the following month**, and that level does not recover later — it drifts down to about
18% by month six. There is no slow build back to health: if the second order does not
happen in the first month or two, it mostly never happens.

Read carefully, the January and February cohorts are the weakest (16–19% in month 1) and
the September–November cohorts are the strongest (24–32%), which lines up with the
seasonal peak below: customers acquired in the run-up to Christmas come back for it.

### 3. 114 of the best customers have already gone quiet

![High-value customers by recency](https://github.com/user-attachments/assets/7219546f-8475-469e-b3f4-d7102540380d)

Taking the top 20% of customers by lifetime revenue (1,180 accounts, £13.5M) and measuring
recency against the last day in the data (9 Dec 2011):

| Status | Customers | Spend in their last 365 days of buying |
| --- | --- | --- |
| Active (ordered in the last 90 days) | 973 | £6.61M |
| Slipping (91–180 days) | 93 | £331k |
| Dormant (180+ days) | **114** | **£908k** |

114 accounts that used to be worth roughly £908k a year between them had not ordered in
six months. This is the output a manager can act on: not a dashboard, a call list.

### 4. The business is seasonal and roughly flat year on year

![Monthly revenue](charts/01_monthly_revenue.png)

Revenue peaks in September–November (Nov 2011: £1.46M) and troughs in January–February
(Jan 2011: £672k). Comparing like with like, January to November: **£8.63M in 2010 against
£8.89M in 2011, about 3% growth**. December 2011 shows £615k because the data stops on
9 December; it is not a collapse in demand.

## What I would do with this

1. **Give the 114 dormant high-value accounts to a human this week.** At £908k of annual
   spend, even a 20% win-back is worth more than most acquisition campaigns.
2. **Treat the second order as the metric.** Since month-1 retention is 21% and flat
   afterwards, the useful experiment is a first-order follow-up (a timed incentive or a
   reorder reminder inside 30 days), measured on month-1 repeat rate, not on opens.
3. **Report revenue concentration alongside growth.** If the top 1% moves, the whole
   year moves; a customer-count dashboard will not show it.

## Limitations

- **Revenue, not profit.** The data has no cost or margin, so a high-revenue wholesaler
  can be a low-margin account. Nothing here says which customers are profitable.
- **Cancellations are measured, not netted.** They are reported as a separate 7.6% of
  sales rather than subtracted order by order.
- **Recency is measured against the end of the data (9 Dec 2011).** A customer who last
  ordered in November 2011 is "active" partly because the dataset stops three weeks later.
  The 180-day dormant group is not affected by that cutoff.
- **Guest orders (13.4% of revenue) are invisible at customer level.** If those are
  disproportionately new customers, the repeat rate here is an upper bound.
- Wholesale accounts distort averages: the mean lifetime value of repeat buyers (£3,985)
  is far above the median, which is why the charts use shares and percentiles rather
  than averages.

## Repository layout

```
README.md                     this file
sql/00_load.sql               load the CSV into DuckDB
sql/01_clean_view.sql         cleaning rules, as views
sql/02_monthly_revenue.sql    Q1: revenue by month
sql/03_customer_concentration.sql  Q2: revenue by customer percentile
sql/04_repeat_vs_onetime.sql  Q3: one-time vs repeat buyers
sql/05_cohort_retention.sql   Q4: retention by first-purchase cohort
sql/06_revenue_at_risk.sql    Q5: high-value customers by recency
scripts/load_data.py          download the dataset from UCI and build the CSV
scripts/run_analysis.py       run every query, write results/*.csv
scripts/make_charts.py        build the charts from those results
results/                      query output, one CSV per question
charts/                       the charts used in this README
data/README.md                dataset documentation
```

## Reproduce it

```bash
pip install -r requirements.txt
python scripts/load_data.py      # downloads the UCI workbook, builds data/online_retail_ii.csv
python scripts/run_analysis.py   # runs sql/*.sql, writes results/*.csv
python scripts/make_charts.py    # writes charts/*.png
```

Everything runs locally in DuckDB; no server, no credentials, no warehouse needed.

---

Written by **Islam Attia** — data analyst, SQL · Python · Excel · Power BI.
[LinkedIn](https://linkedin.com/in/eslam-data-analyst99) · [GitHub](https://github.com/Eslamattia110)

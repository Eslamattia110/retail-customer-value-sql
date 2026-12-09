# Data

The dataset is not committed to this repository. Run `python scripts/load_data.py`
from the project root and it will download and prepare everything.

**Source:** UCI Machine Learning Repository, *Online Retail II*
(<https://archive.ics.uci.edu/dataset/502/online+retail+ii>).

- All transactions of a UK-based, registered non-store online retailer that
  mainly sells all-occasion giftware. Many of its customers are wholesalers.
- Period: 1 December 2009 to 9 December 2011.
- 1,067,371 rows across two sheets (one per year), 8 columns:
  invoice number, stock code, description, quantity, invoice date, unit price
  (in GBP), customer ID and country.
- The customer ID is missing on a large share of rows (guest checkouts and
  some manual entries). Those rows are kept in the revenue totals but cannot be
  used for customer-level analysis, so every customer-level query filters them
  out and the README states how much revenue that leaves out.
- Licence: Creative Commons Attribution 4.0 International (CC BY 4.0),
  as stated on the dataset page.
- Citation: Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning
  Repository. <https://doi.org/10.24432/C5CG6D>

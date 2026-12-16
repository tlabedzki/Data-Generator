# Data Generator

[![Tests](https://github.com/tlabedzki/Data-Generator/actions/workflows/tests.yml/badge.svg)](https://github.com/tlabedzki/Data-Generator/actions/workflows/tests.yml)
![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![Release](https://img.shields.io/github/v/release/tlabedzki/Data-Generator)](https://github.com/tlabedzki/Data-Generator/releases)
[![Polski](docs/img/flag-pl.svg "Polski")](READMEPL.md)

Generates data for Lumo, a fully fictional Polish online shop: 23 linked tables, from orders and reviews to competitor
prices, shop costs, suppliers, stock and markdowns, web sessions, returns and A/B tests, for analytics practice.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/app-demo-dark.svg">
  <img alt="The app, illustrated: the generated shop's key numbers and revenue chart, then the parameters, Large and Generate, and November dragged up on the month weights to reshape the season" src="docs/img/app-demo.svg">
</picture>

**Stack:** Python · pandas · NumPy · Faker · Dash with Mantine · Plotly · pytest

## Why

Real shop data is private, and public sets are small, too clean or missing the answer. Data Generator gives
analysts, trainers and BI teams a shop that behaves like a real one: customers who come back or churn, Black Friday
peaks, baskets of products bought together, cancelled orders, late parcels that cost stars, campaigns that move
traffic and A/B tests with a known true effect.
Truth columns hold the right answer, so you can check your analysis, and a Large dataset takes about 5 seconds.

## What you can analyse

Each row starts with a question a shop asks; the last column says where the true answer sits.

| Question | Method and tables | Answer to check against |
|---|---|---|
| How fast do sales grow, and how big is the November peak? | Seasonality and forecasting on `sales_data` | `annual_growth_rate`, `base_monthly_seasonality`, `special_days` in `settings/` |
| Which customers come back, and which churn and when? | Cohort retention, RFM, churn and customer value models (BG/NBD) on `customer_data`, `order_data` | `customer_segment`, `true_churn_date`, `true_purchase_rate` |
| Which products are bought together? | Market basket analysis (support, confidence, lift) on `sales_data` | `complements` in `settings/basket_settings.py` |
| Which channel brings the orders, and did the campaign pay for itself? | Funnel, attribution and ROAS on `session_data`, `campaign_data`, `order_data` | `true_daily_lift` per campaign |
| Which orders never turn into revenue, and which payment methods fail? | Cancellation and payment failure rates by method, month and reason on `order_data` | `payment_failure_rate`, `cancellation_rate` in `settings/` |
| Do late parcels and faulty products cost stars? | Rating analysis on `review_data` with `shipment_data` (`is_late`) and `return_data` (reasons) | `review_score_weights` in `settings/` |
| Is the A/B test result real? | Significance test, confidence interval, sample ratio mismatch and A/A test on `experiment_data`, `experiment_assignment_data`, `session_data` | `true_effect`, `has_sample_ratio_mismatch` |
| Is our price competitive, and where is it far above or below the market? | Price index (our price / median competitor price) by product, category and shop on `competitor_prices`, `product_data`, `price_history` | `competitor_strategy`, `true_price_level`, `true_market_price_gross` |
| What does each product really earn after shipping, returns, payment fees and commission? | Contribution margin by product: spread `carrier_cost` and `payment_fee` over order lines, add return costs and `affiliate_commission`, on `sales_data`, `shipment_data`, `return_data`, `payment_data` | rates in `settings/commerce_settings.py` (Shop costs); the costs add up to the grosz |
| Do discounts sell more, and what drives returns and late deliveries? | Price elasticity, promotion uplift, return and delivery rates on `sales_data`, `price_history`, `return_data`, `shipment_data` | settings in `docs/settings.md` |
| What should the shop order from each supplier, and when? | Demand forecasting, safety stock and reorder policy on `order_data`, `stock_movement_data`, `purchase_order_data`, `product_supplier_data`; backtest on simulated stock | `true_lead_time_mean_days`, `true_lead_time_cv`; with `stockouts = True`, `lost_demand_data` (demand the empty shelf lost) |
| Which stock does not sell, and how much cash does a markdown bring back? | Stock ageing, days of cover and the demand response to markdowns on `stock_movement_data`, `price_history`, `markdown_data`, `outlet_data`, with `markdowns = True` | `true_uplift`, `true_elasticity` in `markdown_data`; the outlet price in `outlet_data` |
| Which orders are fraud, and when did the shop go down? | Fraud and anomaly detection on `order_data`, `anomaly_data` | `is_fraud`, `anomaly_data` |
| Can you trust the data before you analyse it? | Data cleaning (missing values, typos, formats, outliers, duplicates) on every table at `data_quality_level` low, medium or high | `quality_issue_data` (clean values) |

## What it does

- Generates 21 linked tables: customers, products, order lines, sales lines, price history, competitor prices,
  shipments, returns, payments, reviews, campaigns, web sessions, experiments, experiment assignments, anomalies,
  data quality issues, suppliers, the supplier of every product, purchase orders, stock movements, lost demand,
  markdowns and outlet sales.
- Models customers over time: signup cohorts, accounts that never order, segments, churn with its true date and
  purchase rate, preferred categories, replenishment and products bought together.
- Shapes demand with monthly and weekday seasonality, special days, hours of the day, price changes, discounts that
  sell more units, cancellations, failed payments, returns and late deliveries in the peak season.
- Prices the same products at five fictional competitors (a discounter, a price matcher that follows our changes, a
  premium shop, a marketplace and a flash sale shop with short sales of 15-30% off) with each shop's true price
  level. Competitor prices never change our demand.
- Charges the shop's own selling costs, without VAT: carrier rates by delivery method and parcel size (a free delivery
  still costs the shop), return labels, handling and goods written off by return reason, payment operator fees by
  method and operator, and affiliate commission on the units the customer kept.
- Buys the goods from fictional suppliers in Poland, Germany and China, each with its order days, pack sizes,
  minimum orders and a lead time that varies around its true mean. A buyer orders "by eye" from the last four weeks
  of sales, and the stock goes down with every order line. With `stockouts = True` an empty shelf loses the sale and
  `lost_demand_data` keeps it; by default an express delivery fills the shelf and the other tables stay as in 1.7.1.
- Marks down slow stock with `markdowns = True`: once a week a manager "by eye" takes 10-50% off stock that would
  last more than 180 days, clears the stock of a product about to be withdrawn at 30-60% off and sells what is left
  to an outlet at 30% of the purchase price. Each markdown raises demand by its true uplift, (markdown price / regular
  price) to the power of minus the category's elasticity. Off by default, so the other tables stay as in 1.8.2.
- Adds channels, campaigns, devices, a session funnel and randomized A/B tests, plus labelled fraud, shop outages and
  optional dirty data.
- Saves CSV or Parquet with values in English or Polish; the same seed gives identical files.

<!-- generated:sample -->

| order_date | order_id | category | product_name | quantity | revenue_gross | order_status | city |
|---|---|---|---|---|---|---|---|
| 2023-01-01 | 100001 | Clothing | T-Shirt H&M Basic Cotton | 1 | 179.00 | delivered | Iława |
| 2023-11-11 | 118441 | Clothing | Dress Reserved Elegant Floral | 1 | 523.02 | delivered | Gdańsk |
| 2024-06-28 | 136911 | Health | Vitamin Supplement Olimp Labs Gold Vita-Min | 2 | 282.30 | delivered | Pobiedziska |

Three of the 80,326 rows of `sales_data` (61 columns: each order line joined with its customer and product), exactly
as `python main.py` writes them with the default English values.

<!-- /generated:sample -->

<!-- generated:metrics -->

The same run keeps the money side of every order. Lines carry the purchase price, so the gross margin of shipped
orders is 36%; refunds take 10.7% off revenue, and cancelled or unpaid orders hold 5.5% of the value ordered. Campaign
costs with `acquisition_channel` give CAC and ROAS, which runs from 4.9 (affiliate) to 19.5 (e-mail).

72% of carts are abandoned, 15% of orders use a campaign voucher code and 71% of shipments go free (above the
free-delivery threshold or picked up in store). 30% of products launch during the period and 15% are discontinued, and
23,172 of the 40,000 accounts order in it: 45% signed up earlier, so their cohorts start before the data does.

The shop's own selling costs are in the data too, without VAT. Carriers take 1.6% of net revenue (a free shipment
still costs the shop 11.33 PLN on average), returns 1.7% on top of the refunds, with 18% of returned units written
off, payment fees 2.0% and affiliate commission 0.6%.

<!-- /generated:metrics -->

## Results

Every chart and number below comes from the default run (seed 42); revenue leaves out cancelled orders and orders
with a failed payment. `python scripts/make_charts.py` regenerates the data, redraws the charts and rewrites the
numbers in this README and in `docs/`;
`python scripts/make_demo_svg.py` builds the animated demo at the top from screenshots of the app.

<!-- generated:results -->

![Sales grow 23% a year, peaking in November](docs/img/monthly-revenue.png)

Revenue grows 23% a year and peaks at 4.9M PLN in November 2024, the Black Friday month.

![Saturday is the quietest day, with 12% of orders](docs/img/weekday-profile.png)

Every weekday lands within 1.6 percentage points of its configured weight: special days such as Black Friday and the
weekly e-mail campaigns on Tuesdays or Thursdays move it, as they would in a real shop.

![Clothing earns 33% of revenue](docs/img/category-mix.png)

Category revenue lands within 3.1 percentage points of the target mix: the generator corrects for average price, so
expensive categories do not take over revenue just because their unit prices are high.

Beyond the charts, 98 of 98 realism criteria pass on the same run. The table shows ten of them;
[docs/realism.md](docs/realism.md) lists all with their values.

| What a real shop does | Default run |
|---|---|
| Orders grow year over year (setting: 20% a year) | **19%** |
| Black Friday 2024 against an average November day | **3.4x** |
| Failed payments, deferred payment against BLIK (setting: 10% / 1.2%) | **9.3% / 1.2%** |
| Revenue from the top 10% of customers | **68%** |
| Cohort retention after 1 and 12 months | **11.4% / 5.6%** |
| Lift of laptop and wireless mouse in one basket (orders) | **16.3 (60 orders)** |
| Return rate, Clothing against Electronics | **27.0% / 5.5%** |
| Average rating: on time / late / defective or damaged | **4.29 / 3.42 / 1.84** |
| A/B test with a true +10% lift: measured lift and 95% CI | **+11.3% [+4.6%, +18.4%]** |
| Labelled fraud orders: value against other orders (orders) | **13.9x (221 fraud orders)** |

<!-- /generated:results -->

## Quickstart

You need Git and Python 3.11. Clone the repository:

```bash
git clone https://github.com/tlabedzki/Data-Generator.git
cd Data-Generator
```

Create and activate a virtual environment. Naming the version picks Python 3.11 even if another one is the default.

| Step | Windows (PowerShell) | macOS and Linux |
|---|---|---|
| Create | `py -3.11 -m venv .venv` | `python3.11 -m venv .venv` |
| Activate | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Check | `python --version` prints `Python 3.11.x` | `python --version` prints `Python 3.11.x` |

If PowerShell says that running scripts is disabled, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once
and activate again. Then install the packages and start the app:

```bash
pip install -r requirements.txt
python -m ui.app
```

Open http://127.0.0.1:8050 in your browser. The app starts at step 1, the parameters; press Ctrl+C in the terminal to
stop it.

### Command line

<!-- generated:cli -->

`python main.py` writes 40,000 customers, 50,000 products and 80,326 order lines (55,568 orders in 2023 and 2024) with
seed 42 and English values, and saves 23 tables as Parquet files in `export/`.

<!-- /generated:cli -->

It takes about 12 seconds on a laptop. Every option lives in `settings/` and [docs/settings.md](docs/settings.md)
describes it: `data_language = "pl"` in `settings/main_settings.py` writes the same data with Polish values, and
`data_quality_level` in `settings/quality_settings.py` turns on dirty data.

### App

The app walks you through four steps: parameters, preview, charts and downloads. Pick a size (Small under a second,
Medium about 1 second, Large about 5 seconds), set the years and growth, and open **Advanced** for the seed, the
dirty data level and the month and weekday weights, which you drag. Three switches there turn the shop's events on
and off: **Stockouts** (lost sales, `lost_demand_data`), **Markdowns** (`markdown_data` and `outlet_data`; needs
Stockouts and takes about 20 s at Small, 1 minute at Medium and 6 minutes at Large) and **Anomalies** (fraud,
outages and return spikes, on by default). A table left empty by a switch says in the preview which one fills it.
Every table downloads as CSV or Parquet, one by one or as a ZIP.

## Data

All people, e-mails, phone numbers, bank account numbers, products, prices, sales and reviews are synthetic:
generated by `func/` with [Faker](https://faker.readthedocs.io/) (`pl_PL`) and NumPy, seed 42; review comments come
from a short list of ready sentences. E-mail addresses use the reserved
domains `example.com`, `example.org` and `example.net`. [docs/data-model.md](docs/data-model.md) shows how the 23
tables link, and [docs/columns.md](docs/columns.md) describes every column and marks the truth columns.

Brand, payment and delivery names (for example Samsung, H&M, PayU, BLIK and InPost) are used only as labels to make
the data look familiar. Products, prices, margins, popularity and market shares are fictional and say nothing about
these companies. Lumo, the shop's name, its competitors Frugalia, Aequo, Maison Orvelle, Mercatoria and Fulmina
and its suppliers (for example Galvio Dystrybucja Sp. z o.o.) are made up for this project and refer to no company
or product of those names.

<!-- generated:data -->

Customer addresses take a real postal code and its main locality from `source/pl_postal_code.csv` (20,553 Polish
postal codes, 3,413 localities), drawn with a weight equal to the number of addresses. Addresses count buildings
rather than residents, so cities with large apartment blocks get fewer customers than their population would suggest:
Warszawa has 1.6% of customers.

<!-- /generated:data -->

Source: [ZnajdzKod.pl](https://znajdzkod.pl/baza-kodow-pocztowych/) na podstawie PRG (GUGiK) i TERYT (GUS),
stan 16.09.2026 (attribution in Polish, as required by the source). The site allows downloading, processing and
publishing its files with this attribution; `scripts/build_postal_codes.py` rebuilds the file from
`kody-pocztowe.csv`.

## Why these tools

Data Generator writes data rather than reading it: one run builds all 23 tables in memory in one process and saves
them, about 44 MB of Parquet in about 12 seconds for the default run. A fresh clone needs no server, account, key or
paid service; the only file it reads is the postal code list in `source/`.

| Tool | What it does here and why it fits | Alternative considered |
|---|---|---|
| NumPy random generators | Every step draws from its own generator seeded with the seed and the step's number (`func/rng.py`), so a new table never shifts the old ones: 1.8.0 added five tables and 1.9.0 two more, and the old tables stayed byte for byte each time. The vectorized engine of 1.2 cut `python main.py` from about 35 to 7 seconds. | One global seed: any change in one step would move the numbers of every step after it. |
| pandas | Every table is a DataFrame that is joined, localized and saved in one place; the generator was built on it from the first version. | – |
| Faker (`pl_PL`) | Fictional Polish names, phone numbers and bank account numbers, seeded with the same seed. | Faker's postal codes: they match no real locality and carry no weight, so codes come from a public file (ZnajdzKod.pl) weighted by the number of addresses. |
| Parquet (pyarrow) | The default output: it keeps dates, nullable integers and booleans as they are and is smaller than CSV. | CSV stays as an option, and the app downloads CSV by default for spreadsheet users. |
| Dash with Mantine | The app: only pip packages and ready components for the form, the tables and the downloads. | Reflex needed Node.js, about 340 npm packages and a one-minute frontend build; Streamlit took the colours and the font but kept its own menus and layout. |
| Plotly | The app's charts; `scripts/make_charts.py` renders the same figures with headless Chrome, so the README shows exactly what the app draws. | Altair, used for the earlier charts, went away together with the Streamlit app. |
| pytest, ruff | 270 tests on small samples in about a minute; lint and tests in CI on every push. | – |

## Project structure

<details><summary>Show the tree</summary>

```
main.py       command-line entry point
ui/           web app (Dash with Mantine)
func/         generation steps, the app service, charts and exports
settings/     every parameter, described in docs/settings.md
source/       postal codes with localities and address counts
scripts/      realism criteria, README charts and numbers, demo, postal code import
docs/         settings, data model, columns, realism criteria, README images
tests/        pytest suite
```

</details>

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

270 pytest tests (about a minute) check table shapes, joins, seed reproducibility, seasonality, customer behaviour
and churn, prices and VAT, competitor prices, shop costs, suppliers and stock, markdowns and the outlet, order status,
returns and ratings,
marketing, experiments, dirty data, exports and the app's callbacks and figures on small samples.
`ruff check .` lints the code and CI runs both on every push; `python scripts/check_realism.py` checks the realism
criteria on the full default run.

## License

MIT, see [LICENSE](LICENSE). [Changelog](CHANGELOG.md).

README last updated: 2026-11-27

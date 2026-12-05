# SegmentIQ — India-Ready Customer Intelligence Platform

SegmentIQ is an independently implemented Streamlit application for retail customer analytics. It features top horizontal navigation, a premium navy/indigo/coral design, INR-first formatting and a reproducible synthetic India-oriented demo dataset.

## Features
- Horizontal workspace tabs: Overview, Data Explorer, Segmentation Lab, Customer Explorer, Growth Playbook and India Market.
- Indian digit grouping and ₹ INR formatting.
- CSV upload and validation with optional Indian retail dimensions.
- RFM features, K-Means clustering, PCA projection, silhouette score, customer profiles and CSV exports.
- India dimensions: City, State, Region, UPI, COD, cards, wallets, Net Banking, D2C, marketplace, retail and social commerce.
- Segment-level retention and growth recommendations.

## Run locally
```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit deployment
The Community Cloud app should use this repository, branch `main`, main file `app.py`. New commits are picked up on the next app rebuild/restart.

## Upload schema
Required: `InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID`.
Optional: `StockCode, Description, City, State, Region, PaymentMethod, SalesChannel, ProductCategory, CustomerType`.
Common aliases such as OrderID, OrderDate, Qty, Price, Customer and PaymentMode are accepted.

**Currency note:** INR is the default display currency. The application does not perform foreign-exchange conversion. If uploaded values are in another currency, change the source data or currency handling before interpreting amounts.

## India market context
The India Market tab uses public indicators with their reporting periods:
- UPI is used by 71% of surveyed urban consumers for e-commerce payments in the 2026 How Urban India Pays survey (Pahlé India Foundation / Amazon Pay; survey of 5,149 consumers and 1,089 merchants).
- Around 50% of incremental e-retail orders in 2025 came from Tier-2+ cities (Bain & Company / Flipkart, How India Shops Online 2026).
- Around 55% of UPI total payment value in 2025 came from Tier-2+ cities (Bain & Company / Flipkart, How India Shops Online 2026).
- KPMG's Q3 FY26 retail snapshot highlights Tier-II / Tier-III city expansion, UPI-led adoption and quick-commerce growth.

These indicators are national context, not calculations from demo data. The demo records are synthetic and do not represent national market shares or customer behaviour.

## Modelling
Recency is days since latest purchase plus one day; Frequency is distinct invoices; Monetary is sum of Quantity × UnitPrice. Frequency and Monetary are log-transformed before standardisation and K-Means. PCA is for visual projection. Silhouette measures cluster separation in feature space, not commercial value. Segment labels are heuristics, not ground-truth classes.

## Tests
```bash
pytest -q
```

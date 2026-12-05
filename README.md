# SegmentIQ — India-Ready Customer Intelligence Platform

SegmentIQ is an independently implemented Streamlit application for retail customer analytics. It now uses top horizontal navigation, a polished navy/indigo/coral design, INR-first formatting and an India-oriented demo dataset.

## Features
- Horizontal workspace tabs: Overview, Data Explorer, Segmentation Lab, Customer Explorer, Growth Playbook and India Market.
- Indian digit grouping and ₹ INR display.
- CSV upload and validation.
- RFM features, K-Means clustering, PCA projection, silhouette score and customer export.
- India dimensions: City, State, Region, UPI, COD, cards, wallets, Net Banking, D2C, marketplace, retail and social commerce.
- Segment-level marketing recommendations and geographic analysis.

## Run locally
```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit deployment
The Streamlit Community Cloud app should use repository `yasharth25/SEGMENTIQ`, branch `main`, main file `app.py`. The deployed app will pick up commits automatically after its next build/restart.

## Upload schema
Required: `InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID`.
Optional: `StockCode, Description, City, State, Region, PaymentMethod, SalesChannel, ProductCategory, CustomerType`.
Common aliases such as OrderID, OrderDate, Qty, Price, Customer and PaymentMode are accepted.

**Currency note:** The application assumes INR for its built-in India demo. Uploaded values are displayed as INR unless the user changes their source data before upload. The app does not perform foreign-exchange conversion.

## India market context
The India Market tab includes selected public reference indicators, clearly labelled with their reporting periods:
- UPI represented 81% of retail digital payment volume in FY 2024–25 (Ministry of Finance / PIB).
- UPI represented 85.5% of payment-system transaction volume in H2 calendar 2025 (RBI Payment Systems Report, December 2025).
- KPMG's Q3 FY26 sector snapshot discusses tier-II / tier-III city expansion as a key retail growth driver.

These are contextual national statistics, not calculations from the demo data. The demo records are synthetic and do not represent national market shares or customer behaviour.

## Modelling
Recency is days since the last purchase relative to the dataset's latest date plus one day; Frequency is distinct invoices; Monetary is total sales. Frequency and Monetary are log-transformed before standardisation and K-Means. PCA is used for visualisation. Cluster labels are heuristic descriptions, not ground-truth categories. Silhouette score measures separation in feature space, not business performance.

## Tests
```bash
pytest -q
```

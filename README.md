# SegmentIQ — India-Ready Customer Intelligence Platform

SegmentIQ is an independently implemented Streamlit app for retail customer analytics. The redesigned experience uses top horizontal navigation, a polished navy/indigo/coral visual system, INR-first formatting and an India-oriented demo dataset.

## Features
- Top tabs: Overview, Data Explorer, Segmentation Lab, Customer Explorer, Growth Playbook and India Market.
- Indian digit grouping and ₹ currency display.
- CSV upload with schema validation and cleaning.
- RFM features, K-Means clustering, PCA projection, silhouette score, segment profiles and exports.
- India-oriented dimensions: City, State, Region, UPI, COD, cards, wallets, Net Banking, D2C, marketplaces, retail, social commerce and product categories.
- Segment-based marketing recommendations and state/city analysis.

## Run locally
```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud
Configure repository `yasharth25/SEGMENTIQ`, branch `main`, main file `app.py`. Existing deployments normally rebuild when the main branch receives a commit; if not, use Manage app → Reboot.

## Upload schema
Required columns: `InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID`.
Optional columns: `StockCode, Description, City, State, Region, PaymentMethod, SalesChannel, ProductCategory, CustomerType`.
Aliases such as OrderID, OrderDate, Qty, Price, Customer and PaymentMode are accepted.

**Currency:** INR is assumed for the built-in demo and displayed by default. Changing the currency symbol is not an FX conversion; upload values must already be denominated in the selected currency.

## India market context
The India Market tab includes selected public references:
- Ministry of Finance / PIB reports UPI represented 81% of retail digital payment volume in FY 2024–25.
- RBI's annual reporting describes UPI as about 84% of total retail payment volume in FY 2024–25.
These are different scopes/definitions; the app labels the relevant source and period. The dashboard does not treat them as metrics from the sample data.

## Important data note
The bundled Indian demo dataset is synthetic. Its city, state, payment and channel mix is illustrative—not a national survey or estimate of Indian retail market shares. Use representative first-party transaction data for business decisions.

## Model methodology
Recency is days since the latest transaction plus one day; Frequency is distinct invoices; Monetary is total sales. Frequency and Monetary are log-transformed before scaling and K-Means. PCA is a visual projection. Silhouette score measures feature-space separation, not commercial performance. Segment names are heuristics, not ground-truth classes.

## Tests
```bash
pytest -q
```

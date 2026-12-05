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
Configure repository `yasharth25/SEGMENTIQ`, branch `main`, main file `app.py`. The deployed app should rebuild when the main branch receives a commit. If it does not, use Manage app → Reboot.

## Upload schema
Required: `InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID`.
Optional: `StockCode, Description, City, State, Region, PaymentMethod, SalesChannel, ProductCategory, CustomerType`.
Common aliases such as OrderID, OrderDate, Qty, Price, Customer and PaymentMode are accepted.

**Currency:** INR is assumed for the built-in demo and displayed by default. Uploaded values are not automatically converted. If a file is denominated in another currency, convert it before using INR-based analysis.

## India market context
The India Market tab references the Ministry of Finance / PIB release that reports UPI represented 81% of retail digital payment volume in FY 2024–25. This is a national contextual indicator, not a calculation from the sample data. Source: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240723

## Important data note
The bundled Indian demo data is synthetic. Its city, state, payment and channel mix is illustrative—not a national survey or estimate of Indian retail market shares. Use representative first-party data for business decisions.

## Model methodology
Recency is days since latest transaction plus one day; Frequency is distinct invoices; Monetary is total sales. Frequency and Monetary are log-transformed before scaling and K-Means. PCA is a visual projection. Silhouette score measures feature-space separation, not commercial performance. Segment names are heuristics, not ground-truth classes.

## Tests
```bash
pytest -q
```

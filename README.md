# SegmentIQ

Customer Intelligence & Predictive Segmentation Platform. Independently implemented with Streamlit, pandas and scikit-learn.

## Features
- Streamlit workspace: Overview, Data Explorer, ML Studio, Customer Intelligence and Marketing Insights
- CSV upload with validation and cleaning
- RFM feature engineering (Recency, Frequency, Monetary)
- K-Means clustering with scaling and log transforms
- PCA coordinates, silhouette score, customer profiling and CSV exports
- Segment-based marketing recommendations
- Reproducible synthetic demo data included

## Run locally
```bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Visit https://share.streamlit.io/ and sign in with GitHub.
2. Choose New app and select `yasharth25/SEGMENTIQ`, branch `main`, file `app.py`.
3. Deploy. No secrets are required.

## Data
The included demo dataset is synthetic. Upload a compatible CSV with columns `InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID`. For real benchmarking, download the [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail) and upload it. Respect UCI's dataset terms and citation requirements.

## Method
Recency is days since the latest dataset transaction plus one day; Frequency is distinct invoices per customer; Monetary is total revenue. Frequency and Monetary are log-transformed before StandardScaler and K-Means. Cluster IDs are arbitrary and business segment labels are descriptive heuristics, not ground-truth categories. Silhouette score measures separation in feature space, not commercial effectiveness.

## Tests
```bash
pytest -q
```

SegmentIQ's application and pipeline code are independently implemented for this repository. Third-party libraries are listed in `requirements.txt`.

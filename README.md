# SegmentIQ — Campus Customer Segmentation

SegmentIQ is a focused customer-segmentation project built around a college-campus use case. It groups visitors to campus outlets using transaction behaviour and displays the groups in an interactive cluster map.

The bundled NIT Rourkela-style campus dataset is **synthetic demo data**. It does not contain actual student, staff, or vendor records and must not be presented as official campus data.

## What the app contains

- **Campus Segments:** the landing page, with customer KPIs, the K-Means cluster map, a compact segment profile table, and short explainable engagement ideas.
- **Transactions & Data:** upload an authorised transaction CSV, inspect records, restore the sample data, and export the current dataset.
- **RFM segmentation:** Recency (days since last purchase), Frequency (number of distinct visits/orders), and Monetary (total spend).
- **K-Means + PCA:** K-Means creates the groups; PCA projects the three RFM dimensions into two dimensions so the groups can be plotted.
- **Model diagnostics:** silhouette score and inertia help inspect the clustering. They are not measures of business success.

## Run locally

~~~bash
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
~~~

## Data format

Required CSV columns:

~~~text
InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID
~~~

Optional columns used for campus context:

~~~text
CampusZone, Outlet, Residence, CustomerType, PaymentMethod, ProductCategory
~~~

Common aliases such as **OrderID**, **OrderDate**, **Qty**, **Price**, **Customer**, **Store**, and **Category** are accepted.

Use anonymised IDs and only data that you are authorised to analyse. The sample file in **data/demo_transactions.csv** is generated for demonstration and does not describe real NIT Rourkela activity. Monetary values are assumed to be INR.

## Model methodology

1. Aggregate transaction rows into one customer profile.
2. Calculate Recency, Frequency, and Monetary.
3. Apply log1p to Frequency and Monetary to reduce skew.
4. Standardise the three features with StandardScaler.
5. Fit K-Means with a user-selectable number of clusters.
6. Use PCA only to visualise the customer profiles in two dimensions.

Segment names are heuristic descriptions based on average RFM patterns. They are not verified labels or predictions of an individual's behaviour. The suggested campus actions are simple rule-based ideas, not a separate trained recommendation model.

## Tests

~~~bash
pytest -q
~~~

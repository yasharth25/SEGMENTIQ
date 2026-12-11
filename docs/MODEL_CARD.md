# SegmentIQ Model Card

## Intended use

SegmentIQ is an educational customer-analytics dashboard for exploring transaction behaviour and forming descriptive customer groups. It is intended for analysis and demonstration, not automated decisions about individuals.

## Data

The bundled campus-style transaction dataset is synthetic. It does not represent actual NIT Rourkela students, staff, vendors, or purchases. Uploaded datasets should contain only data the operator is authorized to process; anonymised customer identifiers are recommended.

The documented input schema includes transaction ID, quantity, invoice date, unit price, and customer ID. Optional campus-context fields can enrich descriptive analysis.

## Feature engineering and models

1. Aggregate transaction records into customer-level profiles.
2. Calculate Recency (days since last transaction), Frequency (distinct visits/orders), and Monetary (total spend).
3. Apply log1p to Frequency and Monetary to reduce skew.
4. Standardise the RFM features with StandardScaler.
5. Fit K-Means using the selected cluster count.
6. Use PCA to project the three-dimensional RFM representation into two dimensions for visualisation.

Cluster labels such as VIP, loyal, regular, or at-risk are heuristic interpretations of average RFM patterns. They are not ground-truth labels, a supervised prediction, or a validated measure of customer intent.

## Evaluation

Silhouette score and inertia are available as clustering diagnostics. They describe aspects of cluster geometry; they do not prove that segments are commercially useful, stable over time, or fair. Evaluate on representative, permissioned data and compare segment stability before using findings in a business process.

## Limitations and risks

- Results depend on data quality, the observation window, feature definitions, scaling, and chosen cluster count.
- Synthetic demo data cannot establish performance on real campus transactions.
- PCA is a visual projection and can hide information from the original feature space.
- Segment-specific growth suggestions are rule-based planning ideas, not causal estimates or guaranteed outcomes.
- Monetary values in the sample campus dataset are illustrative INR values.

Do not use cluster membership as the sole basis for eligibility, pricing, access, or other consequential decisions about a person.

## Reproducibility

Install dependencies and run the dashboard:

```bash
python -m pip install -r requirements.txt
pytest -q
streamlit run app.py
```

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


CAMPUS_METADATA = [
    "CampusZone", "Outlet", "Residence", "CustomerType",
    "PaymentMethod", "ProductCategory"
]


def _mode_or_unknown(series: pd.Series) -> str:
    modes = series.dropna().astype(str).mode()
    return modes.iloc[0] if not modes.empty else "Unknown"


def prepare_rfm(transactions: pd.DataFrame) -> pd.DataFrame:
    """Build one RFM profile per campus customer."""
    df = transactions.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

    grouped = (
        df.groupby("CustomerID")
        .agg(
            LastPurchase=("InvoiceDate", "max"),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("Revenue", "sum"),
        )
        .reset_index()
    )
    grouped["Recency"] = (reference_date - grouped["LastPurchase"]).dt.days

    for column in CAMPUS_METADATA:
        if column in df.columns:
            values = (
                df.groupby("CustomerID")[column]
                .agg(_mode_or_unknown)
                .rename(column)
            )
            grouped = grouped.merge(values, on="CustomerID", how="left")

    keep = ["CustomerID", "Recency", "Frequency", "Monetary"] + [
        column for column in CAMPUS_METADATA if column in grouped.columns
    ]
    return (
        grouped[keep]
        .replace([np.inf, -np.inf], np.nan)
        .dropna(subset=["Recency", "Frequency", "Monetary"])
        .query("Monetary > 0")
        .reset_index(drop=True)
    )


def run_segmentation(rfm: pd.DataFrame, k: int = 4):
    """Scale RFM features, fit K-Means, and project clusters with PCA."""
    if len(rfm) <= k:
        raise ValueError(f"Need more than {k} customers to create {k} clusters.")

    features = rfm[["Recency", "Frequency", "Monetary"]].astype(float).copy()
    features["Frequency"] = np.log1p(features["Frequency"])
    features["Monetary"] = np.log1p(features["Monetary"])

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)
    model = KMeans(n_clusters=k, random_state=42, n_init=20)
    labels = model.fit_predict(scaled)

    result = rfm.copy()
    result["Cluster"] = labels
    profiles = result.groupby("Cluster").agg(
        Recency=("Recency", "mean"),
        Frequency=("Frequency", "mean"),
        Monetary=("Monetary", "mean"),
    )

    names = {}
    used_names = {}
    median_recency = profiles["Recency"].median()
    median_frequency = profiles["Frequency"].median()
    median_monetary = profiles["Monetary"].median()

    for cluster, row in profiles.iterrows():
        if row["Frequency"] >= median_frequency and row["Recency"] <= median_recency:
            base = "Frequent Visitors"
        elif row["Monetary"] >= median_monetary:
            base = "High-Spend Visitors"
        elif row["Recency"] >= median_recency:
            base = "Less-Recent Visitors"
        else:
            base = "Occasional Visitors"

        used_names[base] = used_names.get(base, 0) + 1
        names[cluster] = (
            base if used_names[base] == 1 else f"{base} {used_names[base]}"
        )

    result["Segment"] = result["Cluster"].map(names)
    result["PCA1"], result["PCA2"] = PCA(
        n_components=2, random_state=42
    ).fit_transform(scaled).T

    score = (
        silhouette_score(scaled, labels)
        if 1 < len(set(labels)) < len(rfm)
        else float("nan")
    )
    return result, {
        "silhouette": float(score),
        "inertia": float(model.inertia_),
        "k": k,
    }


def segment_summary(segmented: pd.DataFrame) -> pd.DataFrame:
    return (
        segmented.groupby("Segment")
        .agg(
            Customers=("CustomerID", "count"),
            AvgRecency=("Recency", "mean"),
            AvgFrequency=("Frequency", "mean"),
            AvgMonetary=("Monetary", "mean"),
            TotalSpend=("Monetary", "sum"),
        )
        .reset_index()
        .round(2)
    )


def make_recommendations(summary: pd.DataFrame) -> pd.DataFrame:
    """Simple, explainable campus engagement ideas based on RFM patterns."""
    actions = {
        "Frequent Visitors": (
            "Visit often and have purchased recently.",
            "Test a simple stamp card, meal bundle, or repeat-visit reward.",
        ),
        "High-Spend Visitors": (
            "Spend more per customer, even if visits are less frequent.",
            "Try useful bundles or limited-time offers for higher-value items.",
        ),
        "Less-Recent Visitors": (
            "Have not visited as recently as other groups.",
            "Test a reminder or event-linked offer to encourage another visit.",
        ),
        "Occasional Visitors": (
            "Visit infrequently and have room to build a routine.",
            "Promote convenient, low-cost options and campus event offers.",
        ),
    }

    rows = []
    for _, row in summary.iterrows():
        key = next(
            (name for name in actions if str(row["Segment"]).startswith(name)),
            "Occasional Visitors",
        )
        signal, suggestion = actions[key]
        rows.append({
            "Segment": row["Segment"],
            "Customers": int(row["Customers"]),
            "Campus pattern": signal,
            "Possible action": suggestion,
        })
    return pd.DataFrame(rows)

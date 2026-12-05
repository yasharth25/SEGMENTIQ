from backend.data_loader import load_sample_data,validate_transactions
from backend.pipeline import prepare_rfm,run_segmentation,segment_summary
import pandas as pd

def test_indian_demo_fields():
    df=load_sample_data()
    assert {"City","State","Region","PaymentMethod","SalesChannel","ProductCategory"}<=set(df.columns)
    assert len(df)>100

def test_rfm_clustering_preserves_indian_context():
    rfm=prepare_rfm(load_sample_data())
    assert {"CustomerID","Recency","Frequency","Monetary","State","Region","PaymentMethod"}<=set(rfm.columns)
    seg,metrics=run_segmentation(rfm,4)
    assert seg.Cluster.nunique()==4 and metrics["k"]==4
    assert len(segment_summary(seg))>0

def test_missing_columns_rejected():
    try: validate_transactions(pd.DataFrame({"foo":[1]}))
    except ValueError as exc: assert "missing required columns" in str(exc).lower()
    else: raise AssertionError("Expected schema validation error")

def test_order_aliases():
    df=pd.DataFrame({"OrderID":["A1"],"Qty":[2],"OrderDate":["2025-01-01"],"Price":[100],"Customer":["42"],"State":["Punjab"]})
    clean=validate_transactions(df)
    assert clean.iloc[0]["CustomerID"]=="42"
    assert clean.iloc[0]["State"]=="Punjab"

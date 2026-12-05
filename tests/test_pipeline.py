from backend.data_loader import load_sample_data,validate_transactions
from backend.pipeline import prepare_rfm,run_segmentation,segment_summary
import pandas as pd

def test_sample_dataset_has_india_fields():
    data=load_sample_data()
    assert {"InvoiceNo","Quantity","InvoiceDate","UnitPrice","CustomerID","City","State","Region","PaymentMethod","SalesChannel"}<=set(data.columns)
    assert len(data)>100

def test_rfm_clustering_preserves_customer_context():
    rfm=prepare_rfm(load_sample_data())
    assert {"CustomerID","Recency","Frequency","Monetary","State","Region","PaymentMethod"}<=set(rfm.columns)
    segmented,metrics=run_segmentation(rfm,4)
    assert segmented.Cluster.nunique()==4 and metrics["k"]==4
    assert len(segment_summary(segmented))>0

def test_validation_rejects_missing_columns():
    try: validate_transactions(pd.DataFrame({"foo":[1]}))
    except ValueError as exc: assert "missing required columns" in str(exc).lower()
    else: raise AssertionError("Expected schema validation error")

def test_validation_accepts_order_aliases():
    frame=pd.DataFrame({"OrderID":["A1"],"Qty":[2],"OrderDate":["2025-01-01"],"Price":[100],"Customer":["42"],"State":["Punjab"]})
    clean=validate_transactions(frame)
    assert clean.iloc[0]["CustomerID"]=="42" and clean.iloc[0]["State"]=="Punjab"

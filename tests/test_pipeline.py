from backend.data_loader import load_sample_data,validate_transactions
from backend.pipeline import prepare_rfm,run_segmentation,segment_summary
import pandas as pd

def test_sample_dataset_schema():
    data=load_sample_data()
    assert {"InvoiceNo","Quantity","InvoiceDate","UnitPrice","CustomerID"}<=set(data.columns)
    assert len(data)>100

def test_rfm_and_clustering():
    rfm=prepare_rfm(load_sample_data())
    assert {"CustomerID","Recency","Frequency","Monetary"}<=set(rfm.columns)
    segmented,metrics=run_segmentation(rfm,4)
    assert segmented.Cluster.nunique()==4 and metrics["k"]==4
    assert len(segment_summary(segmented))>0

def test_validation_rejects_missing_columns():
    try: validate_transactions(pd.DataFrame({"foo":[1]}))
    except ValueError as exc: assert "missing required columns" in str(exc).lower()
    else: raise AssertionError("Expected schema validation error")

import pandas as pd

from backend.data_loader import load_sample_data, validate_transactions
from backend.pipeline import prepare_rfm, run_segmentation, segment_summary


def test_campus_demo_fields_and_volume():
    data = load_sample_data()
    assert {"CampusZone", "Outlet", "Residence", "CustomerType"} <= set(data.columns)
    assert len(data) > 100
    assert data["CustomerID"].nunique() >= 200


def test_rfm_and_kmeans_pipeline():
    rfm = prepare_rfm(load_sample_data())
    assert {"CustomerID", "Recency", "Frequency", "Monetary", "Outlet"} <= set(rfm.columns)
    segmented, metrics = run_segmentation(rfm, 4)
    assert segmented["Cluster"].nunique() == 4
    assert metrics["k"] == 4
    assert {"PCA1", "PCA2", "Segment"} <= set(segmented.columns)
    assert len(segment_summary(segmented)) > 0


def test_missing_columns_are_rejected():
    try:
        validate_transactions(pd.DataFrame({"foo": [1]}))
    except ValueError as error:
        assert "missing required columns" in str(error).lower()
    else:
        raise AssertionError("Expected schema validation error")


def test_common_column_aliases_are_supported():
    data = pd.DataFrame({
        "OrderID": ["NTR-1"],
        "Qty": [2],
        "OrderDate": ["2026-10-12"],
        "Price": [75],
        "Customer": ["NITR-0001"],
        "Store": ["Main Canteen"],
    })
    cleaned = validate_transactions(data)
    assert cleaned.iloc[0]["CustomerID"] == "NITR-0001"
    assert cleaned.iloc[0]["Outlet"] == "Main Canteen"

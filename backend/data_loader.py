import numpy as np
import pandas as pd

REQUIRED = ["InvoiceNo", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID"]
OPTIONAL = [
    "StockCode", "Description", "CampusZone", "Outlet", "Residence",
    "CustomerType", "PaymentMethod", "ProductCategory"
]

ALIASES = {
    "InvoiceNo": ["invoiceno", "invoice", "orderid", "transactionid"],
    "StockCode": ["stockcode", "productid", "sku"],
    "Description": ["description", "productname", "item"],
    "Quantity": ["quantity", "qty", "units"],
    "InvoiceDate": ["invoicedate", "date", "orderdate", "transactiondate"],
    "UnitPrice": ["unitprice", "price", "sellingprice", "amountperunit"],
    "CustomerID": ["customerid", "customer", "userid", "visitorid"],
    "CampusZone": ["campuszone", "zone", "locationzone"],
    "Outlet": ["outlet", "store", "counter", "vendor"],
    "Residence": ["residence", "residencetype", "hostelstatus"],
    "CustomerType": ["customertype", "usertype", "role", "customerrole"],
    "PaymentMethod": ["paymentmethod", "payment", "paymentmode"],
    "ProductCategory": ["productcategory", "category", "itemcategory"],
}


def validate_transactions(frame: pd.DataFrame) -> pd.DataFrame:
    """Normalize and validate transaction-level campus data."""
    df = frame.copy()
    aliases = {
        str(column).lower().replace(" ", "").replace("_", ""): column
        for column in df.columns
    }
    mapping = {}
    for target, candidates in ALIASES.items():
        for candidate in candidates:
            key = candidate.lower().replace(" ", "").replace("_", "")
            if key in aliases:
                mapping[aliases[key]] = target
                break
    df = df.rename(columns=mapping)

    missing = [column for column in REQUIRED if column not in df.columns]
    if missing:
        raise ValueError(
            "CSV is missing required columns: " + ", ".join(missing)
        )

    if "StockCode" not in df:
        df["StockCode"] = "UNKNOWN"
    if "Description" not in df:
        df["Description"] = "Campus purchase"

    keep = REQUIRED + [column for column in OPTIONAL if column in df.columns]
    df = df[keep].copy()
    df["InvoiceDate"] = pd.to_datetime(
        df["InvoiceDate"], errors="coerce", dayfirst=True
    )
    for column in ["Quantity", "UnitPrice"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["CustomerID"] = df["CustomerID"].astype("string").str.strip()
    df["InvoiceNo"] = df["InvoiceNo"].astype("string").str.strip()
    df = df.dropna(
        subset=["InvoiceNo", "InvoiceDate", "Quantity", "UnitPrice", "CustomerID"]
    )
    df = df[
        (df["InvoiceNo"] != "")
        & (df["CustomerID"] != "")
        & (df["Quantity"] > 0)
        & (df["UnitPrice"] > 0)
    ]
    for column in [
        "CampusZone", "Outlet", "Residence", "CustomerType",
        "PaymentMethod", "ProductCategory"
    ]:
        if column in df:
            df[column] = df[column].fillna("Unknown").astype(str).str.strip()

    if df.empty:
        raise ValueError("No valid campus transactions remain after cleaning.")

    return df.sort_values("InvoiceDate").reset_index(drop=True)


def load_sample_data(n_customers: int = 280, seed: int = 27) -> pd.DataFrame:
    """
    Generate reproducible, fictional campus purchase records for a demo.
    This is not actual NIT Rourkela student, staff, or vendor data.
    """
    rng = np.random.default_rng(seed)

    outlets = [
        ("Main Canteen", "Central Campus"),
        ("Hostel Canteen", "Hostel Zone"),
        ("Campus Cafe", "Academic Zone"),
        ("Stationery and Print", "Academic Zone"),
        ("Convenience Store", "Hostel Zone"),
    ]
    categories = [
        "Meals", "Snacks", "Beverages", "Stationery",
        "Printing", "Daily Essentials", "Campus Merchandise"
    ]
    residences = ["Hosteller", "Day Scholar", "Research Scholar", "Faculty / Staff"]
    customer_types = ["Student", "Student", "Research Scholar", "Faculty / Staff"]
    payments = ["UPI", "Cash", "Card"]

    rows = []
    start = pd.Timestamp("2026-06-01")
    invoice_number = 1

    for customer_number in range(1, n_customers + 1):
        cohort = (customer_number - 1) % 4
        customer_id = f"NITR-{customer_number:04d}"
        residence = str(rng.choice(residences, p=[0.56, 0.23, 0.13, 0.08]))
        customer_type = str(rng.choice(customer_types, p=[0.66, 0.15, 0.11, 0.08]))

        if cohort == 0:
            order_count = int(rng.integers(24, 43))
            date_window = 95
            spend_range = (35, 230)
        elif cohort == 1:
            order_count = int(rng.integers(10, 22))
            date_window = 145
            spend_range = (70, 360)
        elif cohort == 2:
            order_count = int(rng.integers(1, 8))
            date_window = 182
            spend_range = (50, 520)
        else:
            order_count = int(rng.integers(3, 12))
            date_window = 155
            spend_range = (240, 1250)

        visit_days = np.sort(rng.integers(0, date_window, size=order_count))
        for day_offset in visit_days:
            invoice_date = start + pd.Timedelta(days=int(day_offset))
            outlet, zone = outlets[int(rng.integers(0, len(outlets)))]
            if cohort == 0:
                category = str(rng.choice(["Meals", "Snacks", "Beverages"], p=[0.58, 0.27, 0.15]))
            elif cohort == 3:
                category = str(rng.choice(
                    ["Stationery", "Printing", "Daily Essentials", "Campus Merchandise"],
                    p=[0.30, 0.25, 0.30, 0.15]
                ))
            else:
                category = str(rng.choice(categories))

            price = round(float(rng.uniform(*spend_range)), 2)
            quantity = int(rng.integers(1, 4))
            payment = str(rng.choice(payments, p=[0.72, 0.20, 0.08]))
            invoice = f"NTR-{invoice_number:07d}"
            invoice_number += 1
            sku = f"CAMP-{int(rng.integers(1, 90)):03d}"

            rows.append({
                "InvoiceNo": invoice,
                "StockCode": sku,
                "Description": category + " purchase",
                "Quantity": quantity,
                "InvoiceDate": invoice_date,
                "UnitPrice": price,
                "CustomerID": customer_id,
                "CampusZone": zone,
                "Outlet": outlet,
                "Residence": residence,
                "CustomerType": customer_type,
                "PaymentMethod": payment,
                "ProductCategory": category,
            })

    return pd.DataFrame(rows, columns=REQUIRED + OPTIONAL)

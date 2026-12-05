import numpy as np
import pandas as pd

REQUIRED={"InvoiceNo","Quantity","InvoiceDate","UnitPrice","CustomerID"}
OPTIONAL=["StockCode","Description","City","State","Region","PaymentMethod","SalesChannel","ProductCategory","CustomerType"]

def validate_transactions(frame:pd.DataFrame)->pd.DataFrame:
    df=frame.copy()
    aliases={c.lower().replace(" ","").replace("_",""):c for c in df.columns}
    choices={
        "InvoiceNo":["invoiceno","invoice","orderid"],
        "StockCode":["stockcode","productid","sku"],
        "Description":["description","productname"],
        "Quantity":["quantity","qty","units"],
        "InvoiceDate":["invoicedate","date","orderdate","transactiondate"],
        "UnitPrice":["unitprice","price","sellingprice","amountperunit"],
        "CustomerID":["customerid","customer","customer_id"],
        "City":["city","customercity"],"State":["state","customerstate"],
        "Region":["region","customerregion"],"PaymentMethod":["paymentmethod","payment","paymentmode"],
        "SalesChannel":["saleschannel","channel"],"ProductCategory":["productcategory","category"],
        "CustomerType":["customertype","segmenttype"]
    }
    mapping={}
    for target,candidates in choices.items():
        for candidate in candidates:
            if candidate in aliases:
                mapping[aliases[candidate]]=target
                break
    df=df.rename(columns=mapping)
    missing=REQUIRED-set(df.columns)
    if missing:
        raise ValueError("CSV is missing required columns: "+", ".join(sorted(missing)))
    keep=list(REQUIRED)+[c for c in OPTIONAL if c in df.columns]
    df=df[keep].copy()
    if "StockCode" not in df: df["StockCode"]="UNKNOWN"
    if "Description" not in df: df["Description"]="Product"
    df["InvoiceDate"]=pd.to_datetime(df["InvoiceDate"],errors="coerce",dayfirst=True)
    for col in ["Quantity","UnitPrice"]:
        df[col]=pd.to_numeric(df[col],errors="coerce")
    df["CustomerID"]=df["CustomerID"].astype("string")
    df=df.dropna(subset=["InvoiceNo","InvoiceDate","Quantity","UnitPrice","CustomerID"])
    df["CustomerID"]=df["CustomerID"].str.strip()
    df=df[(df.Quantity>0)&(df.UnitPrice>0)&(df.CustomerID!="")]
    df=df[~df.InvoiceNo.astype(str).str.startswith("C")]
    for col in ["City","State","Region","PaymentMethod","SalesChannel","ProductCategory","CustomerType"]:
        if col in df: df[col]=df[col].fillna("Unknown").astype(str).str.strip()
    if df.empty: raise ValueError("No valid sales transactions remain after cleaning.")
    return df.sort_values("InvoiceDate").reset_index(drop=True)

def load_sample_data(n_customers=320,seed=27):
    """Create reproducible synthetic Indian retail transactions for an instant product demo."""
    rng=np.random.default_rng(seed)
    city_map=[
        ("Mumbai","Maharashtra","West"),("Pune","Maharashtra","West"),("Ahmedabad","Gujarat","West"),
        ("Delhi","Delhi","North"),("Jaipur","Rajasthan","North"),("Lucknow","Uttar Pradesh","North"),
        ("Bengaluru","Karnataka","South"),("Chennai","Tamil Nadu","South"),("Hyderabad","Telangana","South"),
        ("Kolkata","West Bengal","East"),("Bhubaneswar","Odisha","East"),("Guwahati","Assam","North East")
    ]
    payment=["UPI","Cash on Delivery","Credit / Debit Card","Net Banking","Wallet"]
    channels=["D2C Website","Marketplace","Retail Store","Social Commerce"]
    categories=["Fashion","Beauty & Personal Care","Electronics","Home & Kitchen","Grocery","Health & Wellness","Accessories"]
    profiles=[(1.7,1.1,1.0),(4.2,2.1,1.8),(2.3,4.8,3.6),(6.5,1.0,.75)]
    rows=[]
    start=pd.Timestamp("2025-01-01")
    for cid in range(1,n_customers+1):
        city,state,region=city_map[(cid-1)%len(city_map)]
        profile=profiles[(cid-1)%len(profiles)]
        orders=max(1,int(rng.poisson(profile[0]*2.4)+1))
        customer_type="Repeat" if orders>1 else "New"
        for order in range(orders):
            date=start+pd.Timedelta(days=int(rng.integers(0,365)))
            invoice=f"IN{cid:05d}{order:03d}"
            pay=str(rng.choice(payment,p=[.52,.19,.19,.06,.04]))
            channel=str(rng.choice(channels,p=[.28,.38,.22,.12]))
            category=str(rng.choice(categories))
            line_count=int(rng.integers(1,4))
            for _ in range(line_count):
                qty=int(rng.integers(1,5)*profile[1])
                price=round(float(rng.uniform(149,3999)*profile[2]),2)
                sku=f"SKU{int(rng.integers(1,180)):04d}"
                rows.append((invoice,sku,category+" product",qty,date,price,str(cid),city,state,region,pay,channel,category,customer_type))
    return pd.DataFrame(rows,columns=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","City","State","Region","PaymentMethod","SalesChannel","ProductCategory","CustomerType"])

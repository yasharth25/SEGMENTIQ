import numpy as np
import pandas as pd

REQUIRED={"InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID"}

def validate_transactions(frame:pd.DataFrame)->pd.DataFrame:
    df=frame.copy()
    aliases={c.lower().replace(" ","").replace("_",""):c for c in df.columns}
    mapping={}
    choices={"InvoiceNo":["invoiceno","invoice"],"StockCode":["stockcode"],"Description":["description"],"Quantity":["quantity","qty"],"InvoiceDate":["invoicedate","date"],"UnitPrice":["unitprice","price"],"CustomerID":["customerid","customer"]}
    for target,candidates in choices.items():
        for candidate in candidates:
            if candidate in aliases: mapping[aliases[candidate]]=target; break
    df=df.rename(columns=mapping)
    missing=REQUIRED-set(df.columns)
    if missing: raise ValueError("CSV is missing required columns: "+", ".join(sorted(missing)))
    df=df[list(REQUIRED)].copy()
    df["InvoiceDate"]=pd.to_datetime(df["InvoiceDate"],errors="coerce",dayfirst=True)
    for col in ["Quantity","UnitPrice","CustomerID"]: df[col]=pd.to_numeric(df[col],errors="coerce")
    df=df.dropna(subset=["InvoiceNo","InvoiceDate","Quantity","UnitPrice","CustomerID"])
    df["CustomerID"]=df["CustomerID"].astype("int64").astype(str)
    df=df[(df.Quantity>0)&(df.UnitPrice>0)]
    df=df[~df.InvoiceNo.astype(str).str.startswith("C")]
    if df.empty: raise ValueError("No valid sales transactions remain after cleaning.")
    return df.sort_values("InvoiceDate").reset_index(drop=True)

def load_sample_data(n_customers=240,seed=17):
    """Create reproducible synthetic retail transactions for an immediate demo."""
    rng=np.random.default_rng(seed); rows=[]; start=pd.Timestamp("2024-01-01")
    profiles=[(1.5,1.2,1.0),(4.0,2.2,1.8),(2.0,5.0,3.8),(7.0,1.0,.7)]
    for cid in range(1,n_customers+1):
        profile=profiles[(cid-1)%len(profiles)]; orders=max(1,int(rng.poisson(profile[0]*2.2)+1))
        for order in range(orders):
            date=start+pd.Timedelta(days=int(rng.integers(0,365))); invoice=f"{cid:04d}-{order:03d}"
            for _ in range(int(rng.integers(1,4))):
                qty=int(rng.integers(1,8)*profile[1]); price=round(float(rng.uniform(2,18)*profile[2]),2)
                rows.append((invoice,f"SKU{int(rng.integers(1,60)):03d}","Demo product",qty,date,price,str(cid)))
    return pd.DataFrame(rows,columns=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID"])

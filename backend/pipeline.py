import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA

def prepare_rfm(transactions:pd.DataFrame)->pd.DataFrame:
    df=transactions.copy(); df["InvoiceDate"]=pd.to_datetime(df["InvoiceDate"]); df["Revenue"]=df["Quantity"]*df["UnitPrice"]
    reference_date=df.InvoiceDate.max()+pd.Timedelta(days=1)
    rfm=df.groupby("CustomerID").agg(LastPurchase=("InvoiceDate","max"),Frequency=("InvoiceNo","nunique"),Monetary=("Revenue","sum")).reset_index()
    rfm["Recency"]=(reference_date-rfm.LastPurchase).dt.days
    return rfm[["CustomerID","Recency","Frequency","Monetary"]].replace([np.inf,-np.inf],np.nan).dropna().query("Monetary>0").reset_index(drop=True)

def run_segmentation(rfm:pd.DataFrame,k:int=4):
    if len(rfm)<=k: raise ValueError(f"Need more than {k} customers to create {k} clusters.")
    features=rfm[["Recency","Frequency","Monetary"]].copy()
    features["Frequency"]=np.log1p(features["Frequency"]); features["Monetary"]=np.log1p(features["Monetary"])
    scaled=StandardScaler().fit_transform(features); model=KMeans(n_clusters=k,random_state=42,n_init=20); labels=model.fit_predict(scaled)
    result=rfm.copy(); result["Cluster"]=labels
    profiles=result.groupby("Cluster").agg(Recency=("Recency","mean"),Frequency=("Frequency","mean"),Monetary=("Monetary","mean"))
    names={}
    for cluster,row in profiles.iterrows():
        if row.Monetary>=profiles.Monetary.quantile(.75) and row.Recency<=profiles.Recency.median(): name="Champions"
        elif row.Recency>=profiles.Recency.quantile(.75): name="At Risk"
        elif row.Frequency>=profiles.Frequency.median(): name="Loyal Regulars"
        else: name="Promising"
        names[cluster]=name
    used={}
    for cluster in sorted(names):
        base=names[cluster]; used[base]=used.get(base,0)+1
        if used[base]>1: names[cluster]=f"{base} {used[base]}"
    result["Segment"]=result.Cluster.map(names)
    result["PCA1"],result["PCA2"]=PCA(n_components=2,random_state=42).fit_transform(scaled).T
    score=silhouette_score(scaled,labels) if len(set(labels))>1 and len(rfm)<10000 else float("nan")
    return result,{"silhouette":score,"inertia":float(model.inertia_),"k":k}

def segment_summary(segmented:pd.DataFrame)->pd.DataFrame:
    return segmented.groupby("Segment").agg(Customers=("CustomerID","count"),AvgRecency=("Recency","mean"),AvgFrequency=("Frequency","mean"),AvgMonetary=("Monetary","mean"),TotalRevenue=("Monetary","sum")).reset_index().round(2)

def make_recommendations(summary:pd.DataFrame)->pd.DataFrame:
    actions={"Champions":("High-value, recently active customers.","Reward loyalty, offer early access and referral incentives."),"Loyal Regulars":("Repeat purchasers with established habits.","Use replenishment reminders, bundles and membership benefits."),"Promising":("Customers with room to grow their relationship.","Use a welcome journey, product education and a second-purchase offer."),"At Risk":("Customers whose last purchase was relatively long ago.","Launch a win-back campaign with personalised recommendations.")}
    rows=[]
    for _,r in summary.iterrows():
        key=next((k for k in actions if r.Segment.startswith(k)),"Promising"); profile,action=actions[key]
        rows.append({"Segment":r.Segment,"Customers":int(r.Customers),"AvgMonetary":r.AvgMonetary,"Profile":profile,"Recommendation":action})
    return pd.DataFrame(rows)

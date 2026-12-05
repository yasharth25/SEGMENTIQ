import streamlit as st
import pandas as pd
import plotly.express as px
from backend.pipeline import prepare_rfm, run_segmentation, segment_summary, make_recommendations
from backend.data_loader import load_sample_data, validate_transactions

st.set_page_config(page_title="SegmentIQ | India Customer Intelligence", page_icon="◈", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--navy:#101a2e;--ink:#17243b;--muted:#718096;--blue:#536dfe;--coral:#f28b68;--line:#e7ebf2}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#f4f6fb;color:var(--ink)}
[data-testid="stSidebar"]{display:none}
.block-container{padding-top:1.7rem;padding-bottom:3rem;max-width:1500px}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.6px;color:var(--ink)}
.hero{background:radial-gradient(circle at 85% 15%,#405b9a 0,#263c68 28%,#101a2e 75%);padding:30px 34px;border-radius:22px;color:#fff;margin-bottom:20px;box-shadow:0 16px 40px rgba(16,26,46,.13)}
.hero h1{color:#fff;font-size:2.35rem;margin:0}.hero p{color:#d4def2;margin:8px 0 0;font-size:1.02rem}
.hero-tag{display:inline-block;border:1px solid #7084b5;background:#ffffff12;color:#e9efff;border-radius:30px;padding:5px 11px;font-size:.76rem;margin-bottom:10px;letter-spacing:.08em}
.kpi{background:#fff;border:1px solid var(--line);border-radius:17px;padding:17px 19px;min-height:112px;box-shadow:0 5px 18px rgba(30,45,75,.035)}
.kpi small{color:var(--muted);font-size:.72rem;font-weight:700;letter-spacing:.08em}.kpi h2{font-size:1.55rem;margin:7px 0 0;color:var(--ink)}
.panel{background:#fff;border:1px solid var(--line);border-radius:17px;padding:18px 20px}
.section-kicker{color:#68789a;font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase}
div[data-testid="stTabs"] button{font-weight:700;border-radius:10px 10px 0 0;padding:12px 18px;color:#596780}
div[data-testid="stTabs"] button[aria-selected="true"]{color:#354fc5;border-bottom:3px solid #536dfe;background:#eef1ff}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700;border:0;min-height:2.65rem}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#4d63e8,#6a7df5)}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:13px 15px;border-radius:14px}
div[data-testid="stMetric"] label{color:#748099}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:13px}
.caption-muted{color:#75819a;font-size:.84rem}
div[data-testid="stAlert"]{border-radius:12px}
</style>
""",unsafe_allow_html=True)

def indian_group(value):
    try:
        number=float(value)
    except (TypeError,ValueError):
        return "0"
    sign="-" if number<0 else ""
    raw=f"{abs(number):,.2f}"
    whole,dec=raw.split(".")
    if len(whole)>3:
        last=whole[-3:]; rest=whole[:-3]
        chunks=[]
        while rest:
            chunks.insert(0,rest[-2:]); rest=rest[:-2]
        whole=",".join(chunks+[last])
    return sign+whole+"."+dec

currency_options={"INR":"₹","USD":"$","GBP":"£"}
def money(value,code):
    return f"{currency_options[code]}{indian_group(value)}"

@st.cache_data
def demo_data():
    return load_sample_data()

if "transactions" not in st.session_state:
    st.session_state.transactions=demo_data()
if "segmented" not in st.session_state:
    st.session_state.segmented=None
if "currency" not in st.session_state:
    st.session_state.currency="INR"

raw=st.session_state.transactions.copy()
raw["InvoiceDate"]=pd.to_datetime(raw["InvoiceDate"],errors="coerce")
raw["Revenue"]=raw["Quantity"]*raw["UnitPrice"]
currency_code=st.session_state.currency

st.markdown("""
<div class="hero">
  <div class="hero-tag">INDIA-READY CUSTOMER ANALYTICS</div>
  <h1>SegmentIQ <span style="color:#ffb18f">◈</span></h1>
  <p>Understand your customers. Find your highest-value segments. Make every campaign count.</p>
</div>
""",unsafe_allow_html=True)

with st.expander("⚙️  DATA & DISPLAY SETTINGS  ·  Upload transactions, choose currency, or reset demo",expanded=False):
    setting_a,setting_b,setting_c=st.columns([1.5,1,1])
    with setting_a:
        uploaded=st.file_uploader("Upload transaction CSV",type=["csv"],help="Required columns: InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID. Optional India fields: City, State, Region, PaymentMethod, SalesChannel, ProductCategory.")
        if uploaded is not None:
            try:
                candidate=validate_transactions(pd.read_csv(uploaded))
                st.session_state.transactions=candidate
                st.session_state.segmented=None
                raw=candidate.copy()
                raw["InvoiceDate"]=pd.to_datetime(raw["InvoiceDate"],errors="coerce")
                raw["Revenue"]=raw["Quantity"]*raw["UnitPrice"]
                st.success(f"Loaded {len(candidate):,} valid transaction rows.")
            except Exception as exc:
                st.error(str(exc))
    with setting_b:
        chosen_currency=st.selectbox("Transaction currency",list(currency_options),index=list(currency_options).index(st.session_state.currency),help="This changes display formatting only; it does not convert your source data.")
        if chosen_currency!=st.session_state.currency:
            st.session_state.currency=chosen_currency
            st.rerun()
    with setting_c:
        st.markdown("**Demo dataset**")
        st.caption("Synthetic Indian retail transactions with cities, states, UPI/COD, channels and categories.")
        if st.button("Reset Indian demo data",use_container_width=True):
            st.session_state.transactions=demo_data()
            st.session_state.segmented=None
            st.session_state.currency="INR"
            st.rerun()

raw=st.session_state.transactions.copy()
raw["InvoiceDate"]=pd.to_datetime(raw["InvoiceDate"],errors="coerce")
raw["Revenue"]=raw["Quantity"]*raw["UnitPrice"]
currency_code=st.session_state.currency
segmented=st.session_state.segmented

overview_tab,data_tab,ml_tab,customer_tab,growth_tab,india_tab=st.tabs([
    "✦ Overview","▤ Data Explorer","◉ Segmentation Lab","◎ Customer Explorer","↗ Growth Playbook","भारत India Market"
])

with overview_tab:
    st.markdown("### Your business, in one view")
    st.caption("A live summary of the currently loaded transaction dataset.")
    total_revenue=raw.Revenue.sum()
    avg_order=raw.groupby("InvoiceNo").Revenue.sum().mean()
    k1,k2,k3,k4,k5=st.columns(5)
    cards=[("TOTAL REVENUE",money(total_revenue,currency_code)),("CUSTOMERS",f"{raw.CustomerID.nunique():,}"),("ORDERS",f"{raw.InvoiceNo.nunique():,}"),("AVG ORDER VALUE",money(avg_order,currency_code)),("PRODUCT LINES",f"{raw.StockCode.nunique():,}")]
    for col,(label,value) in zip([k1,k2,k3,k4,k5],cards):
        col.markdown(f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.55,1])
    with left:
        st.markdown("#### Revenue trend")
        monthly=raw.set_index("InvoiceDate").resample("MS").Revenue.sum().reset_index()
        monthly["RevenueLabel"]=monthly.Revenue.map(lambda x:money(x,currency_code))
        fig=px.area(monthly,x="InvoiceDate",y="Revenue",template="plotly_white",color_discrete_sequence=["#536dfe"])
        fig.update_traces(line_width=3,fillcolor="rgba(83,109,254,.13)",hovertemplate="%{x|%b %Y}<br>Revenue: %{y:,.0f}<extra></extra>")
        fig.update_layout(margin=dict(l=5,r=5,t=10,b=5),height=330,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",yaxis_title=f"Revenue ({currency_code})",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("#### Revenue by region")
        if "Region" in raw.columns:
            region=raw.groupby("Region",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False)
            fig=px.pie(region,names="Region",values="Revenue",hole=.62,color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#f2bd55","#8796b5"])
            fig.update_layout(height=330,margin=dict(l=0,r=0,t=10,b=5),legend_title="")
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Add a Region column to unlock regional insights.")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### Best-performing product categories")
        if "ProductCategory" in raw.columns:
            cat=raw.groupby("ProductCategory",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False).head(7)
            fig=px.bar(cat,x="Revenue",y="ProductCategory",orientation="h",template="plotly_white",color="Revenue",color_continuous_scale=["#c9d2ff","#536dfe"])
            fig.update_layout(height=300,margin=dict(l=5,r=5,t=5,b=5),coloraxis_showscale=False,xaxis_title=f"Revenue ({currency_code})",yaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No ProductCategory field found.")
    with c2:
        st.markdown("#### Payment mix")
        if "PaymentMethod" in raw.columns:
            pay=raw.groupby("PaymentMethod",as_index=False).agg(Orders=("InvoiceNo","nunique"),Revenue=("Revenue","sum")).sort_values("Orders",ascending=False)
            fig=px.bar(pay,x="PaymentMethod",y="Orders",template="plotly_white",color="PaymentMethod",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#f2bd55","#8796b5"])
            fig.update_layout(height=300,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),xaxis_title="",yaxis_title="Orders")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Add PaymentMethod to see UPI, COD, card and wallet patterns.")
    st.markdown('<div class="caption-muted">Demo dataset is synthetic and designed to demonstrate India-oriented analytics. It is not a survey or a representation of the entire Indian retail market.</div>',unsafe_allow_html=True)

with data_tab:
    st.markdown("### Transaction data workspace")
    st.caption("Review the data, spot quality issues and export the cleaned transaction table.")
    q1,q2,q3,q4=st.columns(4)
    q1.metric("Rows",f"{len(raw):,}")
    q2.metric("Unique customers",f"{raw.CustomerID.nunique():,}")
    q3.metric("Missing customer IDs",f"{raw.CustomerID.isna().sum():,}")
    q4.metric("Returns / invalid qty",f"{(raw.Quantity<=0).sum():,}")
    st.markdown("#### Data preview")
    st.dataframe(raw.head(500),use_container_width=True,hide_index=True)
    st.download_button("⬇ Download transactions CSV",raw.to_csv(index=False).encode("utf-8"),"segmentiq_india_transactions.csv","text/csv")
    st.markdown("#### Supported India-specific fields")
    st.write("City · State · Region · PaymentMethod (UPI / COD / Cards / Wallet / Net Banking) · SalesChannel (D2C / Marketplace / Retail / Social) · ProductCategory · CustomerType")

with ml_tab:
    st.markdown("### Customer segmentation lab")
    st.caption("Create behavioural groups using Recency, Frequency and Monetary value.")
    controls,explain=st.columns([1,2])
    with controls:
        k=st.slider("Number of clusters (K)",3,8,4)
        run=st.button("✦ Run customer segmentation",type="primary",use_container_width=True)
    with explain:
        st.markdown('<div class="panel"><b>What the model learns</b><br><span class="caption-muted">Recency: days since last purchase · Frequency: distinct orders · Monetary: total customer spend. Frequency and spend are log-transformed before scaling.</span></div>',unsafe_allow_html=True)
    if run:
        try:
            with st.spinner("Building RFM profiles and fitting K-Means..."):
                rfm=prepare_rfm(raw)
                result,metrics=run_segmentation(rfm,k)
                st.session_state.segmented=result
                st.session_state.metrics=metrics
                segmented=result
        except Exception as exc:
            st.error(f"Could not build segments: {exc}")
    segmented=st.session_state.segmented
    if segmented is not None:
        m=st.session_state.metrics
        a,b,c,d=st.columns(4)
        a.metric("Customers segmented",f"{len(segmented):,}")
        b.metric("Clusters",str(m["k"]))
        c.metric("Silhouette score",f"{m['silhouette']:.3f}" if pd.notna(m["silhouette"]) else "N/A")
        d.metric("Model inertia",f"{m['inertia']:,.1f}")
        l,r=st.columns([1.25,1])
        with l:
            st.markdown("#### Customer map · PCA projection")
            fig=px.scatter(segmented,x="PCA1",y="PCA2",color="Segment",hover_data=["CustomerID","Recency","Frequency","Monetary"],template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5","#ad7bd2"])
            fig.update_layout(height=400,margin=dict(l=5,r=5,t=5,b=5),legend_title="Segment")
            st.plotly_chart(fig,use_container_width=True)
        with r:
            st.markdown("#### Segment profile")
            st.dataframe(segment_summary(segmented),use_container_width=True,hide_index=True)
        st.download_button("⬇ Export all segmented customers",segmented.to_csv(index=False).encode("utf-8"),"segmentiq_customer_segments.csv","text/csv")
    else:
        st.info("Select K and run the model to unlock customer segments, cluster visualisation and downloadable results.")

with customer_tab:
    st.markdown("### Customer explorer")
    if segmented is None:
        st.info("Run the model in Segmentation Lab first.")
    else:
        segment_names=sorted(segmented.Segment.unique())
        chosen=st.selectbox("Choose a customer segment",segment_names)
        subset=segmented[segmented.Segment==chosen].copy()
        if "State" in subset.columns:
            states=["All states"]+sorted(subset.State.dropna().astype(str).unique().tolist())
            state_choice=st.selectbox("Filter by state",states)
            if state_choice!="All states": subset=subset[subset.State.astype(str)==state_choice]
        a,b,c=st.columns(3)
        a.metric("Customers in view",f"{len(subset):,}")
        b.metric("Average customer spend",money(subset.Monetary.mean(),currency_code))
        c.metric("Average recency",f"{subset.Recency.mean():.1f} days")
        st.dataframe(subset.sort_values("Monetary",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("⬇ Export filtered customers",subset.to_csv(index=False).encode("utf-8"),"segmentiq_filtered_customers.csv","text/csv")

with growth_tab:
    st.markdown("### Growth playbook")
    st.caption("Translate customer behaviour into practical retention, activation and revenue actions.")
    if segmented is None:
        st.info("Run the model in Segmentation Lab to generate recommendations.")
    else:
        recs=make_recommendations(segment_summary(segmented))
        for _,r in recs.iterrows():
            with st.container(border=True):
                left,right=st.columns([1.25,2])
                with left:
                    st.markdown(f"#### {r.Segment}")
                    st.metric("Customers",f"{r.Customers:,}")
                    st.caption("Average spend: "+money(r.AvgMonetary,currency_code))
                with right:
                    st.markdown("**Customer signal**")
                    st.write(r.Profile)
                    st.markdown("**Recommended action**")
                    st.write(r.Recommendation)
        st.markdown("#### Segment value comparison")
        summary=segment_summary(segmented)
        fig=px.bar(summary,x="Segment",y="TotalRevenue",color="Segment",template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
        fig.update_layout(height=320,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),yaxis_title=f"Revenue ({currency_code})",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)

with india_tab:
    st.markdown("### India market lens")
    st.caption("Explore geography, digital payment mix, channels and category performance in the dataset you loaded.")
    if "State" in raw.columns:
        state_perf=raw.groupby(["State","Region"],as_index=False).agg(Revenue=("Revenue","sum"),Orders=("InvoiceNo","nunique"),Customers=("CustomerID","nunique")).sort_values("Revenue",ascending=False)
        a,b=st.columns([1.2,1])
        with a:
            st.markdown("#### State-wise revenue")
            fig=px.bar(state_perf.head(12),x="Revenue",y="State",orientation="h",color="Region",template="plotly_white")
            fig.update_layout(height=420,margin=dict(l=5,r=5,t=5,b=5),xaxis_title=f"Revenue ({currency_code})",yaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        with b:
            st.markdown("#### Regional performance")
            region=raw.groupby("Region",as_index=False).agg(Revenue=("Revenue","sum"),Orders=("InvoiceNo","nunique"))
            st.dataframe(region.sort_values("Revenue",ascending=False),use_container_width=True,hide_index=True)
            st.markdown("#### Top cities")
            city=raw.groupby(["City","State"],as_index=False).Revenue.sum().sort_values("Revenue",ascending=False).head(10)
            st.dataframe(city,use_container_width=True,hide_index=True)
    else:
        st.info("Add State, City and Region columns to unlock geographic analysis.")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### Digital & offline payment behaviour")
        if "PaymentMethod" in raw.columns:
            p=raw.groupby("PaymentMethod",as_index=False).agg(Orders=("InvoiceNo","nunique"),Revenue=("Revenue","sum"))
            fig=px.pie(p,names="PaymentMethod",values="Orders",hole=.58,template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
            fig.update_layout(height=330,margin=dict(l=0,r=0,t=5,b=5))
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("PaymentMethod field not found.")
    with c2:
        st.markdown("#### Sales channel mix")
        if "SalesChannel" in raw.columns:
            ch=raw.groupby("SalesChannel",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False)
            fig=px.bar(ch,x="SalesChannel",y="Revenue",color="SalesChannel",template="plotly_white")
            fig.update_layout(height=330,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),yaxis_title=f"Revenue ({currency_code})",xaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("SalesChannel field not found.")
    if "ProductCategory" in raw.columns:
        st.markdown("#### Category demand in the Indian customer base")
        cat=raw.groupby("ProductCategory",as_index=False).agg(Revenue=("Revenue","sum"),Orders=("InvoiceNo","nunique")).sort_values("Revenue",ascending=False)
        st.dataframe(cat,use_container_width=True,hide_index=True)
    st.markdown('<div class="caption-muted">India-oriented demo dimensions include UPI, COD, cards, wallets, Indian states and regions, D2C, marketplaces and retail. These are fields in the sample dataset—not claims about national market shares. For business decisions, upload your own representative customer data.</div>',unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div class="caption-muted">SegmentIQ · Built for customer analytics in India · Currency display is configurable and does not perform FX conversion.</div>',unsafe_allow_html=True)

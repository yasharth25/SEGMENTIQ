import streamlit as st
import pandas as pd
import plotly.express as px
from backend.pipeline import prepare_rfm, run_segmentation, segment_summary, make_recommendations
from backend.data_loader import load_sample_data, validate_transactions

st.set_page_config(page_title="SegmentIQ | India Customer Intelligence", page_icon="◈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#f4f6fb;color:#17243b}
[data-testid="stSidebar"]{display:none}
.block-container{padding-top:1.4rem;padding-bottom:3rem;max-width:1500px}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.6px;color:#17243b}
.hero{background:radial-gradient(circle at 86% 10%,#405b9a 0,#263c68 30%,#101a2e 76%);padding:30px 34px;border-radius:22px;color:white;margin-bottom:18px;box-shadow:0 16px 40px #101a2e20}
.hero h1{color:white;font-size:2.3rem;margin:0}.hero p{color:#d4def2;margin:8px 0 0;font-size:1rem}
.hero-tag{display:inline-block;border:1px solid #7084b5;background:#ffffff12;color:#e9efff;border-radius:30px;padding:5px 11px;font-size:.73rem;margin-bottom:10px;letter-spacing:.1em}
.kpi{background:white;border:1px solid #e7ebf2;border-radius:16px;padding:16px 18px;min-height:105px;box-shadow:0 5px 18px #1e2d4b08}
.kpi small{color:#718096;font-size:.7rem;font-weight:700;letter-spacing:.08em}.kpi h2{font-size:1.45rem;margin:7px 0 0;color:#17243b}
.panel{background:white;border:1px solid #e7ebf2;border-radius:16px;padding:17px 19px}
div[data-testid="stTabs"] button{font-weight:700;border-radius:10px 10px 0 0;padding:11px 14px;color:#596780}
div[data-testid="stTabs"] button[aria-selected="true"]{color:#354fc5;border-bottom:3px solid #536dfe;background:#eef1ff}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700;border:0;min-height:2.6rem}
.stButton>button[kind="primary"]{background:linear-gradient(90deg,#4d63e8,#6a7df5)}
div[data-testid="stMetric"]{background:white;border:1px solid #e7ebf2;padding:12px 14px;border-radius:13px}
div[data-testid="stDataFrame"]{border:1px solid #e7ebf2;border-radius:12px;overflow:hidden}
[data-testid="stExpander"]{background:white;border:1px solid #e7ebf2;border-radius:13px}
.small-muted{color:#77839a;font-size:.82rem}
</style>""",unsafe_allow_html=True)

def inr(value):
    try: n=float(value)
    except (ValueError,TypeError): return "₹0.00"
    sign="-" if n<0 else ""
    whole,dec=f"{abs(n):,.2f}".split(".")
    if len(whole)>3:
        last=whole[-3:]; rest=whole[:-3]; groups=[]
        while rest: groups.insert(0,rest[-2:]); rest=rest[:-2]
        whole=",".join(groups+[last])
    return f"{sign}₹{whole}.{dec}"

@st.cache_data
def demo_data(): return load_sample_data()

if "transactions" not in st.session_state: st.session_state.transactions=demo_data()
if "segmented" not in st.session_state: st.session_state.segmented=None
raw=st.session_state.transactions.copy()
raw["InvoiceDate"]=pd.to_datetime(raw["InvoiceDate"],errors="coerce")
raw["Revenue"]=raw["Quantity"]*raw["UnitPrice"]
segmented=st.session_state.segmented

st.markdown('<div class="hero"><div class="hero-tag">INDIA-READY CUSTOMER ANALYTICS</div><h1>SegmentIQ <span style="color:#ffb18f">◈</span></h1><p>Understand your customers. Find your highest-value segments. Make every campaign count.</p></div>',unsafe_allow_html=True)

with st.expander("⚙️ DATA SETTINGS · Upload your transactions or restore the Indian demo dataset",expanded=False):
    upcol,infocol=st.columns([1.4,1])
    with upcol:
        upload=st.file_uploader("Upload transaction CSV",type=["csv"],help="Required: InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID. Optional: City, State, Region, PaymentMethod, SalesChannel, ProductCategory.")
        if upload is not None:
            try:
                st.session_state.transactions=validate_transactions(pd.read_csv(upload))
                st.session_state.segmented=None
                st.success(f"Loaded {len(st.session_state.transactions):,} valid transaction rows.")
                st.rerun()
            except Exception as e: st.error(str(e))
    with infocol:
        st.markdown("**Indian retail demo**")
        st.caption("Synthetic Indian cities, states, regions, payment methods, sales channels and product categories.")
        if st.button("Restore demo dataset"):
            st.session_state.transactions=demo_data(); st.session_state.segmented=None; st.rerun()

raw=st.session_state.transactions.copy()
raw["InvoiceDate"]=pd.to_datetime(raw["InvoiceDate"],errors="coerce")
raw["Revenue"]=raw["Quantity"]*raw["UnitPrice"]
segmented=st.session_state.segmented

tabs=st.tabs(["✦ Overview","▤ Data Explorer","◉ Segmentation Lab","◎ Customer Explorer","↗ Growth Playbook","🇮🇳 India Market"])
overview,data_tab,ml,customers,growth,india=tabs

with overview:
    st.markdown("### Your business, in one view")
    st.caption("Live summary of the currently loaded transaction dataset · Amounts displayed in Indian rupees.")
    avg_order=raw.groupby("InvoiceNo").Revenue.sum().mean()
    values=[("TOTAL REVENUE",inr(raw.Revenue.sum())),("CUSTOMERS",f"{raw.CustomerID.nunique():,}"),("ORDERS",f"{raw.InvoiceNo.nunique():,}"),("AVG ORDER VALUE",inr(avg_order)),("PRODUCT LINES",f"{raw.StockCode.nunique():,}")]
    cols=st.columns(5)
    for col,(label,value) in zip(cols,values): col.markdown(f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.55,1])
    with left:
        st.markdown("#### Revenue trend")
        monthly=raw.set_index("InvoiceDate").resample("MS").Revenue.sum().reset_index()
        fig=px.area(monthly,x="InvoiceDate",y="Revenue",template="plotly_white",color_discrete_sequence=["#536dfe"])
        fig.update_traces(line_width=3,fillcolor="rgba(83,109,254,.13)",hovertemplate="%{x|%b %Y}<br>Revenue: ₹%{y:,.0f}<extra></extra>")
        fig.update_layout(height=325,margin=dict(l=5,r=5,t=10,b=5),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",yaxis_title="Revenue (INR)",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.markdown("#### Revenue by region")
        if "Region" in raw:
            region=raw.groupby("Region",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False)
            fig=px.pie(region,names="Region",values="Revenue",hole=.62,color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
            fig.update_layout(height=325,margin=dict(l=0,r=0,t=8,b=5),legend_title="")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Add Region to your CSV to unlock regional insights.")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### Top product categories")
        if "ProductCategory" in raw:
            cat=raw.groupby("ProductCategory",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False).head(8)
            fig=px.bar(cat,x="Revenue",y="ProductCategory",orientation="h",template="plotly_white",color="Revenue",color_continuous_scale=["#c9d2ff","#536dfe"])
            fig.update_layout(height=300,margin=dict(l=5,r=5,t=5,b=5),coloraxis_showscale=False,xaxis_title="Revenue (INR)",yaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("ProductCategory column not found.")
    with c2:
        st.markdown("#### Payment method mix")
        if "PaymentMethod" in raw:
            pay=raw.groupby("PaymentMethod",as_index=False).agg(Orders=("InvoiceNo","nunique"),Revenue=("Revenue","sum")).sort_values("Orders",ascending=False)
            fig=px.bar(pay,x="PaymentMethod",y="Orders",color="PaymentMethod",template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
            fig.update_layout(height=300,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),xaxis_title="",yaxis_title="Orders")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Add PaymentMethod to compare UPI, COD, cards and wallets.")
    st.caption("The included dataset is synthetic and illustrates Indian retail fields; it is not a survey or a national market estimate.")

with data_tab:
    st.markdown("### Transaction data workspace")
    a,b,c,d=st.columns(4)
    a.metric("Transaction rows",f"{len(raw):,}")
    b.metric("Unique customers",f"{raw.CustomerID.nunique():,}")
    c.metric("Missing customer IDs",f"{raw.CustomerID.isna().sum():,}")
    d.metric("Non-positive quantities",f"{(raw.Quantity<=0).sum():,}")
    st.markdown("#### Data preview")
    st.dataframe(raw.head(500),use_container_width=True,hide_index=True)
    st.download_button("⬇ Download transactions CSV",raw.to_csv(index=False).encode("utf-8"),"segmentiq_india_transactions.csv","text/csv")
    st.markdown("#### Supported Indian retail fields")
    st.write("City · State · Region · PaymentMethod (UPI / COD / Card / Wallet / Net Banking) · SalesChannel (D2C / Marketplace / Retail / Social Commerce) · ProductCategory · CustomerType")

with ml:
    st.markdown("### Customer segmentation lab")
    st.caption("Discover groups using Recency, Frequency and Monetary value.")
    controls,details=st.columns([1,2])
    with controls:
        k=st.slider("Number of clusters (K)",3,8,4)
        run=st.button("✦ Run customer segmentation",type="primary",use_container_width=True)
    with details:
        st.markdown('<div class="panel"><b>RFM model features</b><br><span class="small-muted">Recency = days since last purchase · Frequency = distinct orders · Monetary = total customer spend. Frequency and Monetary are log-transformed before scaling.</span></div>',unsafe_allow_html=True)
    if run:
        try:
            with st.spinner("Building customer profiles and fitting K-Means..."):
                rfm=prepare_rfm(raw)
                result,metrics=run_segmentation(rfm,k)
                st.session_state.segmented=result; st.session_state.metrics=metrics; segmented=result
        except Exception as e: st.error(f"Segmentation could not run: {e}")
    segmented=st.session_state.segmented
    if segmented is None: st.info("Choose K and run the model to unlock customer segments and visualisations.")
    else:
        m=st.session_state.metrics
        a,b,c,d=st.columns(4)
        a.metric("Customers segmented",f"{len(segmented):,}")
        b.metric("Clusters",str(m["k"]))
        c.metric("Silhouette score",f"{m['silhouette']:.3f}" if pd.notna(m["silhouette"]) else "N/A")
        d.metric("Model inertia",f"{m['inertia']:,.1f}")
        left,right=st.columns([1.25,1])
        with left:
            st.markdown("#### Customer map · PCA projection")
            fig=px.scatter(segmented,x="PCA1",y="PCA2",color="Segment",hover_data=["CustomerID","Recency","Frequency","Monetary"],template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5","#ad7bd2"])
            fig.update_layout(height=390,margin=dict(l=5,r=5,t=5,b=5),legend_title="Segment")
            st.plotly_chart(fig,use_container_width=True)
        with right:
            st.markdown("#### Segment profiles")
            st.dataframe(segment_summary(segmented),use_container_width=True,hide_index=True)
        st.download_button("⬇ Export segmented customers",segmented.to_csv(index=False).encode("utf-8"),"segmentiq_customer_segments.csv","text/csv")

with customers:
    st.markdown("### Customer explorer")
    if segmented is None: st.info("Run the model in Segmentation Lab first.")
    else:
        names=sorted(segmented.Segment.unique())
        selected=st.selectbox("Choose customer segment",names)
        subset=segmented[segmented.Segment==selected].copy()
        if "State" in subset:
            state_options=["All states"]+sorted(subset.State.dropna().astype(str).unique())
            state=st.selectbox("Filter by state",state_options)
            if state!="All states": subset=subset[subset.State.astype(str)==state]
        a,b,c=st.columns(3)
        a.metric("Customers in view",f"{len(subset):,}")
        b.metric("Average customer spend",inr(subset.Monetary.mean()))
        c.metric("Average recency",f"{subset.Recency.mean():.1f} days")
        st.dataframe(subset.sort_values("Monetary",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("⬇ Export filtered customers",subset.to_csv(index=False).encode("utf-8"),"segmentiq_filtered_customers.csv","text/csv")

with growth:
    st.markdown("### Growth playbook")
    st.caption("Turn customer behaviour into retention, activation and revenue actions.")
    if segmented is None: st.info("Run the model in Segmentation Lab to generate segment recommendations.")
    else:
        recs=make_recommendations(segment_summary(segmented))
        for _,r in recs.iterrows():
            with st.container(border=True):
                left,right=st.columns([1.1,2])
                with left:
                    st.markdown(f"#### {r.Segment}"); st.metric("Customers",f"{r.Customers:,}"); st.caption("Average spend: "+inr(r.AvgMonetary))
                with right:
                    st.markdown("**Customer signal**"); st.write(r.Profile)
                    st.markdown("**Suggested campaign**"); st.write(r.Recommendation)
        summary=segment_summary(segmented)
        fig=px.bar(summary,x="Segment",y="TotalRevenue",color="Segment",template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
        fig.update_layout(height=300,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),yaxis_title="Revenue (INR)",xaxis_title="")
        st.plotly_chart(fig,use_container_width=True)

with india:
    st.markdown("### India market lens")
    st.caption("Combine your own sales data with a few dated, publicly reported indicators of India's retail and payments landscape.")
    facts=st.columns(3)
    facts[0].markdown('<div class="kpi"><small>UPI SHARE OF RETAIL DIGITAL PAYMENT VOLUME</small><h2>81%</h2><p class="small-muted">FY 2024–25 · Ministry of Finance / PIB</p></div>',unsafe_allow_html=True)
    facts[1].markdown('<div class="kpi"><small>UPI SHARE OF PAYMENT VOLUME</small><h2>85.5%</h2><p class="small-muted">H2 calendar 2025 · RBI Payment Systems Report</p></div>',unsafe_allow_html=True)
    facts[2].markdown('<div class="kpi"><small>RETAIL MARKET GROWTH CONTEXT</small><h2>Tier II / III</h2><p class="small-muted">KPMG identifies smaller-city expansion as a major growth driver.</p></div>',unsafe_allow_html=True)
    st.markdown("**What these signals mean for customer analytics**")
    st.write("- Track UPI alongside COD, cards and wallets rather than treating all digital payments as one bucket.")
    st.write("- Compare metros with Tier II / Tier III cities using your own City, State and pin-code data.")
    st.write("- Build separate retention journeys for frequent essentials buyers, festive-season shoppers and high-ticket discretionary buyers.")
    st.write("- Measure marketplace, D2C, retail-store and social-commerce cohorts separately.")
    st.markdown("#### Your dataset · state performance")
    if "State" in raw:
        state_perf=raw.groupby(["State","Region"],as_index=False).agg(Revenue=("Revenue","sum"),Orders=("InvoiceNo","nunique"),Customers=("CustomerID","nunique")).sort_values("Revenue",ascending=False)
        l,r=st.columns([1.2,1])
        with l:
            fig=px.bar(state_perf.head(12),x="Revenue",y="State",orientation="h",color="Region",template="plotly_white")
            fig.update_layout(height=410,margin=dict(l=5,r=5,t=5,b=5),xaxis_title="Revenue (INR)",yaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        with r:
            st.markdown("**Top cities**")
            city=raw.groupby(["City","State"],as_index=False).Revenue.sum().sort_values("Revenue",ascending=False).head(12)
            st.dataframe(city,use_container_width=True,hide_index=True)
    else: st.info("Add State and City fields to your transaction file to unlock geographic analysis.")
    p1,p2=st.columns(2)
    with p1:
        st.markdown("#### Payment behaviour")
        if "PaymentMethod" in raw:
            pay=raw.groupby("PaymentMethod",as_index=False).agg(Orders=("InvoiceNo","nunique"),Revenue=("Revenue","sum"))
            fig=px.pie(pay,names="PaymentMethod",values="Orders",hole=.58,template="plotly_white",color_discrete_sequence=["#536dfe","#f28b68","#32a89a","#e0ad42","#8796b5"])
            fig.update_layout(height=315,margin=dict(l=0,r=0,t=5,b=5))
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("PaymentMethod not available.")
    with p2:
        st.markdown("#### Channel performance")
        if "SalesChannel" in raw:
            ch=raw.groupby("SalesChannel",as_index=False).Revenue.sum().sort_values("Revenue",ascending=False)
            fig=px.bar(ch,x="SalesChannel",y="Revenue",color="SalesChannel",template="plotly_white")
            fig.update_layout(height=315,showlegend=False,margin=dict(l=5,r=5,t=5,b=5),yaxis_title="Revenue (INR)",xaxis_title="")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("SalesChannel not available.")
    st.markdown("#### Public market references")
    st.markdown("- [Ministry of Finance / PIB: UPI accounted for 81% of retail digital payment volume in FY 2024–25](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240723)")
    st.markdown("- [RBI Payment Systems Report, December 2025: UPI represented 85.5% of payment volume in H2 2025](https://www.rbi.org.in/Scripts/PublicationsView.aspx?id=23813)")
    st.markdown("- [KPMG: Indian retail sector snapshot, Q3 FY26](https://assets.kpmg.com/content/dam/kpmgsites/in/pdf/2026/03/the-indian-retail-sector-q3fy26.pdf)")
    st.caption("These national indicators are context, not benchmarks calculated from your uploaded data. Demo state/payment/channel distributions are synthetic, not estimates of national market shares.")

st.markdown("---")
st.markdown('<div class="small-muted">SegmentIQ · India-first customer analytics · INR is the default display currency. Source transaction values are not automatically converted.</div>',unsafe_allow_html=True)

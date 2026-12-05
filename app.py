import streamlit as st
import pandas as pd
import plotly.express as px
from backend.pipeline import prepare_rfm, run_segmentation, segment_summary, make_recommendations
from backend.data_loader import load_sample_data, validate_transactions

st.set_page_config(page_title="SegmentIQ | Customer Intelligence", page_icon="◈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#f5f6fa;color:#182238}
[data-testid="stSidebar"]{background:#111b31}
[data-testid="stSidebar"] *{color:#eef2ff}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.5px}
.hero{background:linear-gradient(120deg,#111b31,#263b66);padding:30px 34px;border-radius:18px;color:white;margin-bottom:22px}
.hero p{color:#cbd5e8;margin-bottom:0}
.kpi{background:white;border:1px solid #e6e9f0;border-radius:14px;padding:18px 20px}
.kpi small{color:#78839a;font-weight:600}.kpi h2{margin:6px 0 0;color:#182238}
.note{background:#fff7ed;border-left:4px solid #f28b5b;padding:12px 15px;border-radius:7px}
</style>""",unsafe_allow_html=True)

st.sidebar.markdown("## ◈ SegmentIQ")
st.sidebar.caption("CUSTOMER INTELLIGENCE STUDIO")
page=st.sidebar.radio("WORKSPACE",["Overview","Data Explorer","ML Studio","Customer Intelligence","Marketing Insights"])
st.sidebar.divider()
st.sidebar.caption("Python · Streamlit · scikit-learn")
st.sidebar.markdown("[Dataset source: UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail)")

@st.cache_data
def sample(): return load_sample_data()
if "transactions" not in st.session_state: st.session_state.transactions=sample()
if "segmented" not in st.session_state: st.session_state.segmented=None

st.markdown('<div class="hero"><h1>SegmentIQ</h1><p>Turn transaction data into customer understanding and actionable growth strategies.</p></div>',unsafe_allow_html=True)
with st.sidebar.expander("Load your data",expanded=False):
    uploaded=st.file_uploader("Upload transaction CSV",type=["csv"])
    if uploaded is not None:
        try:
            st.session_state.transactions=validate_transactions(pd.read_csv(uploaded))
            st.session_state.segmented=None
            st.success("Transaction file loaded.")
        except Exception as exc: st.error(str(exc))
    if st.button("Restore demo dataset",use_container_width=True):
        st.session_state.transactions=sample(); st.session_state.segmented=None; st.rerun()

raw=st.session_state.transactions
if page=="Overview":
    st.subheader("Your customer base, at a glance")
    a,b,c,d=st.columns(4)
    metrics=[("TRANSACTIONS",f"{len(raw):,}"),("UNIQUE CUSTOMERS",f"{raw.CustomerID.nunique():,}"),("TOTAL REVENUE",f"£{(raw.Quantity*raw.UnitPrice).sum():,.0f}"),("DATE RANGE",f"{(raw.InvoiceDate.max()-raw.InvoiceDate.min()).days:,} days")]
    for col,(label,value) in zip([a,b,c,d],metrics): col.markdown(f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',unsafe_allow_html=True)
    left,right=st.columns([1.4,1])
    with left:
        st.markdown("### Monthly revenue")
        monthly=raw.assign(Revenue=raw.Quantity*raw.UnitPrice).set_index("InvoiceDate").resample("MS").Revenue.sum().reset_index()
        st.plotly_chart(px.area(monthly,x="InvoiceDate",y="Revenue",template="plotly_white",color_discrete_sequence=["#536dfe"]),use_container_width=True)
    with right:
        st.markdown("### Dataset snapshot"); st.dataframe(raw.head(8),use_container_width=True,hide_index=True)
        st.markdown('<div class="note">Demo mode uses synthetic transaction data. Upload the UCI Online Retail file or your own compatible CSV for real-data analysis.</div>',unsafe_allow_html=True)
    st.markdown("### How SegmentIQ works")
    x,y,z=st.columns(3)
    x.markdown("**01 · Prepare**  \nClean transactions and calculate Recency, Frequency and Monetary value.")
    y.markdown("**02 · Discover**  \nUse K-Means to group customers with similar purchasing behaviour.")
    z.markdown("**03 · Activate**  \nTranslate each segment into practical retention and growth actions.")
elif page=="Data Explorer":
    st.subheader("Data Explorer"); st.caption("Inspect transaction quality before modelling.")
    a,b,c=st.columns(3)
    a.metric("Rows",f"{len(raw):,}"); b.metric("Missing customer IDs",f"{raw.CustomerID.isna().sum():,}"); c.metric("Negative quantities",f"{(raw.Quantity<=0).sum():,}")
    st.dataframe(raw.head(500),use_container_width=True,hide_index=True)
    st.download_button("Download transactions",raw.to_csv(index=False).encode(),"segmentiq_transactions.csv","text/csv")
elif page=="ML Studio":
    st.subheader("ML Studio"); st.write("Build customer-level RFM features and fit a K-Means segmentation model.")
    k=st.slider("Number of customer segments (K)",3,8,4)
    if st.button("Run segmentation",type="primary"):
        try:
            with st.spinner("Preparing RFM features and fitting K-Means..."):
                rfm=prepare_rfm(raw); seg,metrics=run_segmentation(rfm,k)
                st.session_state.segmented=seg; st.session_state.metrics=metrics
        except Exception as exc: st.error(str(exc))
    if st.session_state.segmented is not None:
        seg=st.session_state.segmented; m=st.session_state.metrics
        a,b,c=st.columns(3); a.metric("Customers clustered",f"{len(seg):,}"); b.metric("Silhouette score",f"{m['silhouette']:.3f}"); c.metric("Clusters",str(seg.Cluster.nunique()))
        st.plotly_chart(px.scatter(seg,x="Frequency",y="Monetary",color="Segment",hover_data=["Recency"],template="plotly_white"),use_container_width=True)
        st.dataframe(segment_summary(seg),use_container_width=True,hide_index=True)
        st.download_button("Download segmented customers",seg.to_csv(index=False).encode(),"segmentiq_segments.csv","text/csv")
    else: st.info("Choose K and run segmentation to generate customer groups.")
elif page=="Customer Intelligence":
    st.subheader("Customer Intelligence")
    if st.session_state.segmented is None: st.info("Run a model in ML Studio first.")
    else:
        seg=st.session_state.segmented; chosen=st.selectbox("Select segment",sorted(seg.Segment.unique())); subset=seg[seg.Segment==chosen]
        a,b,c=st.columns(3); a.metric("Customers",f"{len(subset):,}"); b.metric("Average spend",f"£{subset.Monetary.mean():,.2f}"); c.metric("Average recency",f"{subset.Recency.mean():.1f} days")
        st.dataframe(subset.sort_values("Monetary",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("Export this segment",subset.to_csv(index=False).encode(),f"{chosen.lower().replace(' ','_')}.csv","text/csv")
else:
    st.subheader("Marketing Insights")
    if st.session_state.segmented is None: st.info("Run a model in ML Studio first.")
    else:
        for _,r in make_recommendations(segment_summary(st.session_state.segmented)).iterrows():
            with st.container(border=True):
                st.markdown(f"### {r.Segment}"); st.write(r.Profile); st.markdown(f"**Suggested action:** {r.Recommendation}")
                st.caption(f"{r.Customers:,} customers · Average spend £{r.AvgMonetary:,.2f}")
st.sidebar.divider(); st.sidebar.caption("SegmentIQ · Independently implemented project")

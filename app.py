import pandas as pd
import plotly.express as px
import streamlit as st

from backend.data_loader import validate_transactions
from backend.pipeline import make_recommendations, prepare_rfm, run_segmentation, segment_summary

st.set_page_config(
    page_title="SegmentIQ | Campus Segmentation",
    page_icon="◈",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f4f6fb; color: #17243b; }
    [data-testid="stSidebar"] { display: none; }
    .block-container { max-width: 1420px; padding-top: 1.35rem; padding-bottom: 2.5rem; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #17243b; letter-spacing: -.45px; }
    .hero {
        background: radial-gradient(circle at 88% 8%, #455c9a 0, #263b68 32%, #111b30 78%);
        padding: 28px 32px; border-radius: 22px; color: white; margin-bottom: 18px;
        box-shadow: 0 14px 36px #101a2e20;
    }
    .hero h1 { color: white; font-size: 2.25rem; margin: 0; }
    .hero p { color: #d4def2; margin: 8px 0 0; font-size: 1rem; }
    .hero-tag {
        display: inline-block; border: 1px solid #7486b5; background: #ffffff12;
        color: #e9efff; border-radius: 30px; padding: 5px 11px; font-size: .72rem;
        margin-bottom: 10px; letter-spacing: .1em; font-weight: 700;
    }
    .kpi {
        background: white; border: 1px solid #e7ebf2; border-radius: 15px;
        padding: 15px 17px; min-height: 94px; box-shadow: 0 5px 18px #1e2d4b08;
    }
    .kpi small { color: #718096; font-size: .69rem; font-weight: 700; letter-spacing: .07em; }
    .kpi h2 { font-size: 1.42rem; margin: 7px 0 0; color: #17243b; }
    .note {
        background: #eef1ff; border: 1px solid #dfe5ff; border-radius: 12px;
        padding: 12px 15px; color: #42527a; font-size: .88rem;
    }
    div[data-testid="stTabs"] button {
        font-weight: 700; border-radius: 10px 10px 0 0; padding: 10px 15px; color: #596780;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #354fc5; border-bottom: 3px solid #536dfe; background: #eef1ff;
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 10px; font-weight: 700; min-height: 2.5rem;
    }
    div[data-testid="stDataFrame"] { border: 1px solid #e7ebf2; border-radius: 12px; overflow: hidden; }
    .small-muted { color: #77839a; font-size: .82rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


@st.cache_data
def demo_data():
    return validate_transactions(pd.read_csv("data/demo_transactions.csv"))


if "transactions" not in st.session_state:
    st.session_state.transactions = demo_data()
if "segmented" not in st.session_state:
    st.session_state.segmented = None
if "metrics" not in st.session_state:
    st.session_state.metrics = None
if "model_k" not in st.session_state:
    st.session_state.model_k = 4

raw = st.session_state.transactions.copy()
raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]

# Fit the default model on first load so the central cluster map is visible immediately.
if st.session_state.segmented is None:
    try:
        initial_rfm = prepare_rfm(raw)
        initial_result, initial_metrics = run_segmentation(initial_rfm, st.session_state.model_k)
        st.session_state.segmented = initial_result
        st.session_state.metrics = initial_metrics
    except Exception as error:
        st.session_state.model_error = str(error)

segmented = st.session_state.segmented

st.markdown(
    """
    <div class="hero">
      <div class="hero-tag">CAMPUS CUSTOMER INTELLIGENCE</div>
      <h1>SegmentIQ <span style="color:#ffb18f">◈</span></h1>
      <p>See how people use campus outlets. Discover customer groups with RFM and K-Means.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tabs = st.tabs(["◉ Campus Segments", "▤ Transactions & Data"])
segments_tab, data_tab = tabs

with segments_tab:
    order_count = raw["InvoiceNo"].nunique()
    customer_count = raw["CustomerID"].nunique()
    total_spend = raw["Revenue"].sum()
    avg_order = raw.groupby("InvoiceNo")["Revenue"].sum().mean()

    kpis = [
        ("CAMPUS CUSTOMERS", f"{customer_count:,}"),
        ("VISITS / ORDERS", f"{order_count:,}"),
        ("TOTAL RECORDED SPEND", money(total_spend)),
        ("AVERAGE ORDER VALUE", money(avg_order)),
    ]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, kpis):
        col.markdown(
            f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    heading_col, control_col = st.columns([2.2, 1])
    with heading_col:
        st.markdown("### Customer cluster map")
        st.caption(
            "Each point is one customer. Nearby points have similar purchase behaviour "
            "across recency, visit frequency, and total spend."
        )
    with control_col:
        chosen_k = st.slider(
            "Number of clusters (K)", min_value=2, max_value=7,
            value=int(st.session_state.model_k), step=1,
        )
        rerun_model = st.button("Update cluster map", type="primary", use_container_width=True)

    if rerun_model:
        try:
            rfm = prepare_rfm(raw)
            result, model_metrics = run_segmentation(rfm, chosen_k)
            st.session_state.segmented = result
            st.session_state.metrics = model_metrics
            st.session_state.model_k = chosen_k
            st.session_state.model_error = None
            segmented = result
        except Exception as error:
            st.error(f"Could not update clusters: {error}")

    segmented = st.session_state.segmented
    if segmented is not None:
        model_metrics = st.session_state.metrics
        metric_cols = st.columns(3)
        metric_cols[0].metric("Customers grouped", f"{len(segmented):,}")
        metric_cols[1].metric("Silhouette score", f"{model_metrics['silhouette']:.3f}")
        metric_cols[2].metric("K-Means inertia", f"{model_metrics['inertia']:,.1f}")

        hover_fields = [
            field for field in [
                "CustomerID", "Recency", "Frequency", "Monetary",
                "CustomerType", "Outlet", "CampusZone"
            ]
            if field in segmented.columns
        ]
        fig = px.scatter(
            segmented,
            x="PCA1",
            y="PCA2",
            color="Segment",
            hover_data=hover_fields,
            template="plotly_white",
            color_discrete_sequence=[
                "#536dfe", "#f28b68", "#24a58c", "#dfa83e",
                "#8a72c4", "#5c9fb3", "#d46b91"
            ],
        )
        fig.update_traces(marker=dict(size=10, opacity=0.82, line=dict(width=0.6, color="white")))
        fig.update_layout(
            height=535,
            margin=dict(l=10, r=15, t=12, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="white",
            legend_title_text="Customer group",
            xaxis_title="Campus behaviour · PCA component 1",
            yaxis_title="Campus behaviour · PCA component 2",
            hoverlabel=dict(namelength=-1),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("### What the groups look like")
        summary = segment_summary(segmented).rename(columns={
            "AvgRecency": "Avg. days since visit",
            "AvgFrequency": "Avg. visits",
            "AvgMonetary": "Avg. spend / customer",
            "TotalSpend": "Combined spend",
        })
        st.dataframe(
            summary,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Avg. spend / customer": st.column_config.NumberColumn(format="₹%.0f"),
                "Combined spend": st.column_config.NumberColumn(format="₹%.0f"),
            },
        )

        with st.expander("Simple ways a campus outlet could respond"):
            suggestions = make_recommendations(segment_summary(segmented))
            for _, item in suggestions.iterrows():
                st.markdown(f"**{item['Segment']}** · {item['Customers']:,} customers")
                st.write(f"{item['Campus pattern']} {item['Possible action']}")
    else:
        st.error(
            "The clustering model could not be created. Check that the dataset contains "
            "enough valid customers and transaction rows."
        )
        if st.session_state.get("model_error"):
            st.caption(st.session_state.model_error)

    st.markdown(
        '<div class="note"><b>How to read this graph:</b> PCA compresses the three RFM '
        "features into two visual dimensions. The axes are not rupees or visit counts. "
        "The colour groups come from K-Means.</div>",
        unsafe_allow_html=True,
    )

with data_tab:
    st.markdown("### Campus transaction data")
    st.caption(
        "The included records are fictional demo data designed around common campus "
        "outlet patterns. They are not actual NIT Rourkela student, staff, or vendor records."
    )

    uploaded = st.file_uploader(
        "Upload your own transaction CSV",
        type=["csv"],
        help=(
            "Required columns: InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID. "
            "CampusZone, Outlet, Residence, CustomerType, PaymentMethod and "
            "ProductCategory are optional."
        ),
    )
    load_col, reset_col = st.columns([1, 1])
    with load_col:
        load_clicked = st.button(
            "Load uploaded CSV",
            type="primary",
            disabled=uploaded is None,
            use_container_width=True,
        )
    with reset_col:
        reset_clicked = st.button("Restore campus demo data", use_container_width=True)

    if load_clicked and uploaded is not None:
        try:
            new_data = validate_transactions(pd.read_csv(uploaded))
            st.session_state.transactions = new_data
            st.session_state.segmented = None
            st.session_state.metrics = None
            st.session_state.model_error = None
            st.rerun()
        except Exception as error:
            st.error(str(error))

    if reset_clicked:
        st.session_state.transactions = demo_data()
        st.session_state.segmented = None
        st.session_state.metrics = None
        st.session_state.model_error = None
        st.rerun()

    raw = st.session_state.transactions.copy()
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
    raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]

    data_metrics = st.columns(4)
    data_metrics[0].metric("Transaction rows", f"{len(raw):,}")
    data_metrics[1].metric("Customers", f"{raw['CustomerID'].nunique():,}")
    data_metrics[2].metric("Outlets", f"{raw['Outlet'].nunique():,}" if "Outlet" in raw else "—")
    data_metrics[3].metric("Missing customer IDs", f"{raw['CustomerID'].isna().sum():,}")

    st.dataframe(raw.head(400), use_container_width=True, hide_index=True)
    st.download_button(
        "Download current transactions",
        raw.to_csv(index=False).encode("utf-8"),
        "segmentiq_campus_transactions.csv",
        "text/csv",
    )

    st.markdown("**Minimum CSV format**")
    st.code(
        "InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID\n"
        "NTR-000001, 2, 2026-10-12, 75, NITR-0001",
        language="csv",
    )
    st.caption(
        "Optional campus fields: CampusZone, Outlet, Residence, CustomerType, "
        "PaymentMethod, ProductCategory. Amounts are assumed to be in INR."
    )

st.divider()
st.caption(
    "SegmentIQ · Campus-focused customer segmentation · Demo records are synthetic; "
    "upload authorised, anonymised campus data for real analysis."
)

import pandas as pd
import plotly.express as px
import streamlit as st

from backend.data_loader import validate_transactions
from backend.pipeline import prepare_rfm, run_segmentation

st.set_page_config(
    page_title="SegmentIQ | Campus Segmentation",
    page_icon="◈",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink:#17233d; --muted:#6f7b91; --line:#e8edf5; --paper:#f5f7fc; --navy:#172747; --blue:#526dff; --coral:#ff866b; --mint:#28b99a; --violet:#8c6ee8; }
    html, body, [class*="css"], [data-testid="stAppViewContainer"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:linear-gradient(180deg,#f4f7fd 0%,#f8f9fc 42%,#f4f6fb 100%); color:var(--ink); }
    [data-testid="stSidebar"] { display:none; }
    .block-container { max-width:1540px; padding-top:1.4rem; padding-bottom:3rem; }
    h1,h2,h3,h4 { font-family:'Manrope',sans-serif; color:var(--ink); letter-spacing:-.55px; }
    h2 { font-weight:800; }
    p,li { line-height:1.6; }
    .hero {
      position:relative; overflow:hidden; display:flex; align-items:center; justify-content:space-between;
      min-height:245px; padding:32px 38px; border-radius:26px; color:white; margin-bottom:22px;
      background:radial-gradient(circle at 76% 20%,#526dff 0%,transparent 27%),radial-gradient(circle at 92% 90%,#fb8c76 0%,transparent 24%),linear-gradient(118deg,#14213d 0%,#1d3158 54%,#263f78 100%);
      box-shadow:0 20px 55px rgba(25,42,78,.18);
    }
    .hero-copy { position:relative; z-index:2; max-width:720px; }
    .hero h1 { color:#fff; font-size:clamp(2.3rem,4vw,3.35rem); line-height:1.04; margin:8px 0 10px; letter-spacing:-1.8px; }
    .hero p { color:#dce5ff; margin:0; font-size:1.03rem; max-width:650px; }
    .hero-tag { display:inline-flex; align-items:center; gap:8px; border:1px solid #ffffff40; background:#ffffff14; color:#e9efff; border-radius:30px; padding:7px 12px; font-size:.68rem; letter-spacing:.13em; font-weight:800; }
    .hero-orbit { width:250px; min-width:210px; height:190px; margin-right:3%; position:relative; z-index:1; }
    .hero-orbit svg { width:100%; height:100%; filter:drop-shadow(0 16px 28px #07132955); }
    .pulse-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px; margin:0 0 24px; }
    .pulse-card { position:relative; overflow:hidden; background:#fff; border:1px solid var(--line); border-radius:18px; padding:17px 19px 16px; box-shadow:0 8px 26px rgba(28,44,78,.055); }
    .pulse-card:after { content:""; position:absolute; right:-22px; top:-27px; width:90px; height:90px; border-radius:50%; background:var(--wash); opacity:.8; }
    .pulse-top { display:flex; align-items:center; justify-content:space-between; gap:8px; color:var(--muted); font-size:.69rem; font-weight:800; letter-spacing:.09em; text-transform:uppercase; }
    .pulse-icon { width:34px; height:34px; display:grid; place-items:center; border-radius:11px; background:var(--wash); color:var(--accent); font-size:1.05rem; }
    .pulse-value { color:var(--ink); font:800 1.75rem 'Manrope',sans-serif; margin-top:11px; letter-spacing:-.8px; }
    .pulse-foot { color:#8490a5; font-size:.76rem; margin-top:2px; }
    .section-kicker { color:#72809a; font-size:.7rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
    .kpi,.insight-card,.definition-card,.soft-panel,.cluster-card { background:#fff; border:1px solid var(--line); border-radius:18px; box-shadow:0 7px 24px rgba(28,44,78,.045); }
    .kpi { padding:17px 19px; min-height:108px; border-top:3px solid var(--accent,#526dff); }
    .kpi small { color:#77849a; font-size:.67rem; font-weight:800; letter-spacing:.1em; }
    .kpi h2 { font-size:1.55rem; margin:8px 0 0; color:var(--ink); }
    .definition-card { padding:17px 18px; min-height:122px; background:linear-gradient(145deg,#fff,#f9faff); }
    .definition-card .term { font-size:.72rem; font-weight:900; letter-spacing:.1em; color:var(--accent,#526dff); }
    .definition-card .meaning { font-size:.85rem; color:#5e6b82; margin-top:7px; line-height:1.55; }
    .insight-card { padding:16px 18px; min-height:116px; border-top:4px solid var(--accent,#526dff); }
    .insight-card .label { font-size:.67rem; color:#7d899e; font-weight:900; letter-spacing:.09em; }
    .insight-card .value { font-family:'Manrope',sans-serif; color:var(--ink); font-weight:800; font-size:1.25rem; margin-top:7px; }
    .insight-card .detail { color:#718098; font-size:.79rem; margin-top:4px; line-height:1.45; }
    .note { background:linear-gradient(110deg,#edf1ff,#fff4ef); border:1px solid #e1e7fb; border-radius:15px; padding:14px 17px; color:#455474; font-size:.87rem; line-height:1.6; }
    .cluster-card { padding:17px 19px; margin-bottom:12px; border-left:5px solid var(--accent,#526dff); }
    .cluster-card h4 { margin:0 0 7px; font-size:1.02rem; }
    .cluster-card p { margin:5px 0; color:#596780; font-size:.86rem; line-height:1.5; }
    div[data-testid="stTabs"] [role="tablist"] { display:flex; gap:10px; border:0!important; background:transparent; padding:8px 2px 16px; }
    div[data-testid="stTabs"] button[role="tab"] { flex:1 1 0; justify-content:center; min-height:58px; padding:13px 16px; border:1px solid #e0e6f1!important; border-radius:15px!important; background:#fff!important; color:#53617b!important; font-weight:800!important; font-size:.9rem!important; box-shadow:0 5px 17px rgba(25,42,76,.055); transition:all .18s ease; }
    div[data-testid="stTabs"] button[role="tab"]:hover { transform:translateY(-2px); border-color:#aebcff!important; box-shadow:0 10px 24px rgba(35,58,105,.11); }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color:#fff!important; background:linear-gradient(115deg,#24395f,#536dff)!important; border-color:#536dff!important; box-shadow:0 9px 24px rgba(67,91,212,.22); }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],div[data-testid="stTabs"] [data-baseweb="tab-border"] { display:none!important; }
    div[data-testid="stTabs"] [role="tabpanel"] { padding-top:1.1rem; }
    div[data-testid="stPlotlyChart"],div[data-testid="stDataFrame"] { background:#fff; border:1px solid var(--line); border-radius:17px; padding:8px; box-shadow:0 6px 22px rgba(28,44,78,.035); overflow:hidden; }
    .stButton>button,.stDownloadButton>button { border-radius:12px; font-weight:800; min-height:2.65rem; border:1px solid #dce3f0; }
    .stButton>button[kind="primary"] { background:linear-gradient(110deg,#263e69,#536dff); border:0; }
    [data-testid="stMetric"] { background:#fff; border:1px solid var(--line); padding:13px 15px; border-radius:15px; box-shadow:0 5px 18px rgba(28,44,78,.04); }
    [data-testid="stMetricLabel"] { color:#748198; font-weight:700; }
    [data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; font-weight:800; }
    .small-muted { color:#77839a; font-size:.82rem; }
    @media(max-width:850px) { .hero { padding:25px 23px; } .hero-orbit { width:150px; min-width:130px; opacity:.65; margin-right:0; } .pulse-grid { grid-template-columns:repeat(2,minmax(0,1fr)); } }
    @media(max-width:560px) { .hero-orbit { display:none; } .pulse-grid { grid-template-columns:1fr 1fr; gap:9px; } .pulse-card { padding:13px; } .pulse-value { font-size:1.35rem; } }
    </style>
""",
    unsafe_allow_html=True,
)

PALETTE = ["#536dfe", "#f28b68", "#24a58c", "#dfa83e", "#8a72c4", "#5c9fb3", "#d46b91"]


def money(value):
    try:
        return f"₹{float(value):,.0f}"
    except (TypeError, ValueError):
        return "₹0"


def safe_score(value):
    try:
        return f"{float(value):.3f}" if pd.notna(value) else "N/A"
    except (TypeError, ValueError):
        return "N/A"


def safe_display_frame(frame):
    """Convert pandas nullable string columns before Streamlit's Arrow conversion."""
    display = frame.copy()
    for column in display.columns:
        if str(display[column].dtype) == "string":
            display[column] = display[column].astype(object)
    return display


@st.cache_data
def demo_data():
    return validate_transactions(pd.read_csv("data/demo_transactions.csv"))


def make_cluster_profile(frame):
    """Aggregate model output into human-readable cluster statistics."""
    profile = (
        frame.groupby(["Cluster", "Segment"])
        .agg(
            Customers=("CustomerID", "nunique"),
            AvgRecency=("Recency", "mean"),
            AvgFrequency=("Frequency", "mean"),
            AvgMonetary=("Monetary", "mean"),
            TotalSpend=("Monetary", "sum"),
        )
        .reset_index()
        .sort_values("Cluster")
    )
    total_customers = profile["Customers"].sum()
    total_spend = profile["TotalSpend"].sum()
    profile["CustomerShare"] = profile["Customers"] / max(total_customers, 1) * 100
    profile["SpendShare"] = profile["TotalSpend"] / max(total_spend, 1) * 100
    return profile


def describe_cluster(row, customer_medians):
    """Explain the cluster using its RFM averages against the full dataset."""
    recency_median, frequency_median, monetary_median = customer_medians
    signals = []

    if row["AvgRecency"] <= recency_median:
        signals.append("purchased more recently than the typical customer")
    else:
        signals.append("has been away longer than the typical customer")

    if row["AvgFrequency"] >= frequency_median:
        signals.append("visits campus outlets more often")
    else:
        signals.append("visits campus outlets less often")

    if row["AvgMonetary"] >= monetary_median:
        signals.append("spends more per customer")
    else:
        signals.append("spends less per customer")

    if row["AvgRecency"] > recency_median and row["AvgFrequency"] < frequency_median:
        action = "Re-engagement opportunity: test a timely reminder, convenient offer, or campus-event promotion."
    elif row["AvgFrequency"] >= frequency_median and row["AvgRecency"] <= recency_median:
        action = "Retention opportunity: test a repeat-visit reward, meal bundle, or simple loyalty benefit."
    elif row["AvgMonetary"] >= monetary_median:
        action = "Value opportunity: understand what drives the larger baskets and test relevant bundles."
    else:
        action = "Habit-building opportunity: make repeat visits easier with useful low-cost options."

    return "This group " + ", ".join(signals) + ".", action


if "transactions" not in st.session_state:
    st.session_state.transactions = demo_data()
if "segmented" not in st.session_state:
    st.session_state.segmented = None
if "metrics" not in st.session_state:
    st.session_state.metrics = None
if "model_k" not in st.session_state:
    st.session_state.model_k = 4

# Data workspace: upload a transaction file or explore the bundled synthetic demo.
st.markdown("### Your data workspace")
with st.expander("＋  Upload data & refine the analysis", expanded=False):
    upload_col, guide_col = st.columns([1.15, 1], gap="large")
    with upload_col:
        uploaded_file = st.file_uploader(
            "Upload transaction data (CSV)",
            type=["csv"],
            help="Required fields: InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID. Common aliases are accepted.",
            key="segmentiq_csv_upload",
        )
        if uploaded_file is not None:
            try:
                uploaded_frame = validate_transactions(pd.read_csv(uploaded_file))
                upload_signature = f"{uploaded_file.name}:{uploaded_file.size}"
                if st.session_state.get("loaded_upload_signature") != upload_signature:
                    st.session_state.transactions = uploaded_frame
                    st.session_state.loaded_upload_signature = upload_signature
                    st.session_state.segmented = None
                    st.session_state.metrics = None
                    st.session_state.active_filter_signature = None
                    for filter_key in ["global_date_range", "global_customer_types", "global_outlets", "global_zones", "global_residences", "global_categories"]:
                        st.session_state.pop(filter_key, None)
                    st.success(f"Loaded {len(uploaded_frame):,} valid transaction rows.")
                    st.rerun()
            except Exception as error:
                st.error(f"Could not load this file: {error}")
    with guide_col:
        st.markdown(
            '<div class="note"><b>Data requirements</b><br>'
            'Required: InvoiceNo, Quantity, InvoiceDate, UnitPrice and CustomerID.<br>'
            'Optional: CampusZone, Outlet, Residence, CustomerType, PaymentMethod and ProductCategory.<br>'
            '<br><b>Privacy:</b> use anonymised customer IDs and only data you are authorised to analyse. '
            'The bundled campus dataset is fictional demo data.</div>',
            unsafe_allow_html=True,
        )

raw_all = st.session_state.transactions.copy()
raw_all["InvoiceDate"] = pd.to_datetime(raw_all["InvoiceDate"], errors="coerce")
raw_all["Revenue"] = raw_all["Quantity"] * raw_all["UnitPrice"]
with st.expander("⌁  Global filters", expanded=True):
    date_col, type_col, outlet_col, zone_col, residence_col, category_col = st.columns([1.5, 1, 1, 1, 1, 1], gap="small")
    min_day = raw_all["InvoiceDate"].min().date()
    max_day = raw_all["InvoiceDate"].max().date()
    with date_col:
        selected_dates = st.date_input(
            "Transaction date range",
            value=(min_day, max_day),
            min_value=min_day,
            max_value=max_day,
            key="global_date_range",
        )
    def filter_options(column):
        if column not in raw_all.columns:
            return []
        return sorted(raw_all[column].dropna().astype(str).unique().tolist())
    with type_col:
        type_options = filter_options("CustomerType")
        selected_types = st.multiselect("Customer type", type_options, default=type_options, key="global_customer_types")
    with outlet_col:
        outlet_options = filter_options("Outlet")
        selected_outlets = st.multiselect("Outlet", outlet_options, default=outlet_options, key="global_outlets")
    with zone_col:
        zone_options = filter_options("CampusZone")
        selected_zones = st.multiselect("Campus zone", zone_options, default=zone_options, key="global_zones")
    with residence_col:
        residence_options = filter_options("Residence")
        selected_residences = st.multiselect("Residence", residence_options, default=residence_options, key="global_residences")
    with category_col:
        category_options = filter_options("ProductCategory")
        selected_categories = st.multiselect("Product category", category_options, default=category_options, key="global_categories")

filtered_transactions = raw_all.copy()
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    date_start, date_end = selected_dates
else:
    date_start = date_end = selected_dates
filtered_transactions = filtered_transactions[
    filtered_transactions["InvoiceDate"].dt.date.between(date_start, date_end)
]
if "CustomerType" in filtered_transactions.columns and selected_types:
    filtered_transactions = filtered_transactions[filtered_transactions["CustomerType"].astype(str).isin(selected_types)]
elif "CustomerType" in filtered_transactions.columns and not selected_types:
    filtered_transactions = filtered_transactions.iloc[0:0]
if "Outlet" in filtered_transactions.columns and selected_outlets:
    filtered_transactions = filtered_transactions[filtered_transactions["Outlet"].astype(str).isin(selected_outlets)]
elif "Outlet" in filtered_transactions.columns and not selected_outlets:
    filtered_transactions = filtered_transactions.iloc[0:0]
if "CampusZone" in filtered_transactions.columns and selected_zones:
    filtered_transactions = filtered_transactions[filtered_transactions["CampusZone"].astype(str).isin(selected_zones)]
elif "CampusZone" in filtered_transactions.columns and not selected_zones:
    filtered_transactions = filtered_transactions.iloc[0:0]
if "Residence" in filtered_transactions.columns and selected_residences:
    filtered_transactions = filtered_transactions[filtered_transactions["Residence"].astype(str).isin(selected_residences)]
elif "Residence" in filtered_transactions.columns and not selected_residences:
    filtered_transactions = filtered_transactions.iloc[0:0]
if "ProductCategory" in filtered_transactions.columns and selected_categories:
    filtered_transactions = filtered_transactions[filtered_transactions["ProductCategory"].astype(str).isin(selected_categories)]
elif "ProductCategory" in filtered_transactions.columns and not selected_categories:
    filtered_transactions = filtered_transactions.iloc[0:0]

filter_signature = (
    str(date_start), str(date_end), tuple(selected_types), tuple(selected_outlets),
    tuple(selected_zones), tuple(selected_residences), tuple(selected_categories), int(st.session_state.model_k),
    str(st.session_state.get("loaded_upload_signature", "demo")),
)
if st.session_state.get("active_filter_signature") != filter_signature:
    st.session_state.segmented = None
    st.session_state.metrics = None
    st.session_state.active_filter_signature = filter_signature

raw = filtered_transactions.copy()
raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]
if raw.empty or raw["CustomerID"].nunique() < 3:
    st.error("These filters leave too few valid records. Widen the date range or select more categories.")
    st.stop()

# Fit the model on the currently filtered customer population.
if st.session_state.segmented is None:
    try:
        first_rfm = prepare_rfm(raw)
        first_result, first_metrics = run_segmentation(first_rfm, st.session_state.model_k)
        st.session_state.segmented = first_result
        st.session_state.metrics = first_metrics
        st.session_state.model_error = None
    except Exception as error:
        st.session_state.model_error = str(error)

st.markdown(
    """
    <div class="hero">
      <div class="hero-copy">
        <div class="hero-tag">✦ &nbsp; CUSTOMER INTELLIGENCE STUDIO</div>
        <h1>Know your customers.<br><span style="color:#ffad96">Grow with insight.</span></h1>
        <p>Turn everyday transactions into meaningful customer groups, discover what drives loyalty, and find your next growth opportunity.</p>
      </div>
      <div class="hero-orbit" aria-hidden="true">
        <svg viewBox="0 0 260 200" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="133" cy="100" r="77" stroke="#FFFFFF35" stroke-width="1.5" stroke-dasharray="4 7"/>
          <circle cx="133" cy="100" r="52" stroke="#FFFFFF45" stroke-width="1.5"/>
          <circle cx="133" cy="100" r="27" fill="#FFFFFF18" stroke="#FFFFFF80"/>
          <circle cx="133" cy="100" r="9" fill="#FFAD96"/>
          <circle cx="133" cy="23" r="13" fill="#7D9AFF" stroke="white" stroke-width="2"/>
          <circle cx="210" cy="100" r="11" fill="#2CC5A4" stroke="white" stroke-width="2"/>
          <circle cx="133" cy="177" r="12" fill="#FF9A7D" stroke="white" stroke-width="2"/>
          <circle cx="56" cy="100" r="10" fill="#B49AFF" stroke="white" stroke-width="2"/>
          <circle cx="78" cy="46" r="7" fill="#F9D77A"/>
          <circle cx="190" cy="47" r="7" fill="#F9D77A"/>
          <circle cx="190" cy="153" r="7" fill="#7DDAF0"/>
          <circle cx="78" cy="153" r="7" fill="#7DDAF0"/>
          <path d="M133 23L190 47L210 100L190 153L133 177L78 153L56 100L78 46L133 23Z" stroke="#FFFFFF55" stroke-width="1.2"/>
          <path d="M133 100L133 23M133 100L210 100M133 100L133 177M133 100L56 100" stroke="#FFFFFF35" stroke-width="1.2"/>
        </svg>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# Live dataset pulse — updates automatically when the dataset changes.
total_customers = int(raw["CustomerID"].nunique())
total_orders = int(raw["InvoiceNo"].nunique())
total_revenue = float(raw["Revenue"].sum())
average_order_value = float(raw.groupby("InvoiceNo")["Revenue"].sum().mean()) if total_orders else 0.0
st.markdown(
    f"""
    <div class="pulse-grid">
      <div class="pulse-card" style="--accent:#536dff;--wash:#edf0ff">
        <div class="pulse-top"><span>Unique customers</span><span class="pulse-icon">♙</span></div>
        <div class="pulse-value">{total_customers:,}</div><div class="pulse-foot">Distinct customer profiles</div>
      </div>
      <div class="pulse-card" style="--accent:#24a58c;--wash:#e8f8f4">
        <div class="pulse-top"><span>Recorded orders</span><span class="pulse-icon">▤</span></div>
        <div class="pulse-value">{total_orders:,}</div><div class="pulse-foot">Unique invoices in the dataset</div>
      </div>
      <div class="pulse-card" style="--accent:#f28b68;--wash:#fff0eb">
        <div class="pulse-top"><span>Total spend</span><span class="pulse-icon">₹</span></div>
        <div class="pulse-value">{money(total_revenue)}</div><div class="pulse-foot">Combined transaction value</div>
      </div>
      <div class="pulse-card" style="--accent:#8a72c4;--wash:#f2edff">
        <div class="pulse-top"><span>Average order value</span><span class="pulse-icon">↗</span></div>
        <div class="pulse-value">{money(average_order_value)}</div><div class="pulse-foot">Average value per invoice</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

segments_tab, customer_tab, cluster_tab, growth_tab = st.tabs([
    "◉  CAMPUS SEGMENTS",
    "◎  CUSTOMER EXPLORER",
    "◈  CLUSTER DEEP DIVE",
    "✦  GROWTH PLAYBOOK",
])

with segments_tab:
    raw = filtered_transactions.copy()
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
    raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]
    segmented = st.session_state.segmented

    st.markdown('<div class="section-kicker">THE ANALYSIS</div>', unsafe_allow_html=True)
    st.markdown("### What does customer segmentation tell us?")
    st.write(
        "Instead of treating every campus customer as one group, SegmentIQ finds customers "
        "whose purchase patterns are similar. It uses three signals — how recently someone "
        "visited, how often they visit, and how much they spend — to form groups that a campus "
        "canteen, cafe, or store can understand and act on."
    )

    rfm_cols = st.columns(3)
    definitions = [
        ("R · RECENCY", "How many days since the customer's latest recorded purchase. Lower is more recent."),
        ("F · FREQUENCY", "How many distinct orders or visits the customer made. Higher means more frequent visits."),
        ("M · MONETARY", "The customer's total recorded spend. Higher means greater total spend in the dataset."),
    ]
    for col, (term, meaning) in zip(rfm_cols, definitions):
        col.markdown(
            f'<div class="definition-card"><div class="term">{term}</div><div class="meaning">{meaning}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    control_col, detail_col = st.columns([1, 2.2])
    with control_col:
        chosen_k = st.slider(
            "Number of clusters (K)",
            min_value=2,
            max_value=7,
            value=int(st.session_state.model_k),
            step=1,
            help="K is the number of customer groups K-Means will create.",
        )
        rerun_model = st.button(
            "Recalculate clusters",
            type="primary",
            use_container_width=True,
        )
    with detail_col:
        st.markdown(
            '<div class="note"><b>What K means:</b> K = 4 asks the model to divide customers into four '
            "groups. Try another value to see how the groups change. K-Means discovers the groups "
            "from RFM behaviour; the human-readable names are assigned afterwards from each group's "
            "average behaviour.</div>",
            unsafe_allow_html=True,
        )

    if rerun_model:
        try:
            rfm = prepare_rfm(raw)
            new_result, new_metrics = run_segmentation(rfm, chosen_k)
            st.session_state.segmented = new_result
            st.session_state.metrics = new_metrics
            st.session_state.model_k = chosen_k
            st.session_state.model_error = None
            segmented = new_result
        except Exception as error:
            st.error(f"Could not recalculate the clusters: {error}")

    segmented = st.session_state.segmented

    if segmented is not None and not segmented.empty:
        metrics = st.session_state.metrics
        profile = make_cluster_profile(segmented)
        color_map = {
            str(row["Segment"]): PALETTE[int(row["Cluster"]) % len(PALETTE)]
            for _, row in profile.iterrows()
        }

        # Interactive segment spotlight: choose a group and see its key signals instantly.
        st.markdown("### ✦ Segment spotlight")
        spotlight_segment = st.selectbox(
            "Explore one customer group",
            profile["Segment"].astype(str).tolist(),
            key="overview_segment_spotlight",
            help="Choose a segment to highlight its size, spending power, and behaviour.",
        )
        spotlight_row = profile[profile["Segment"].astype(str) == spotlight_segment].iloc[0]
        spotlight_color = color_map[spotlight_segment]
        spotlight_left, spotlight_right = st.columns([1, 2.2], gap="large")
        with spotlight_left:
            share_fig = px.pie(
                pd.DataFrame({
                    "Slice": ["This segment", "Other customers"],
                    "Share": [
                        float(spotlight_row["CustomerShare"]),
                        max(0.0, 100.0 - float(spotlight_row["CustomerShare"])),
                    ],
                }),
                names="Slice",
                values="Share",
                hole=0.76,
                color="Slice",
                color_discrete_map={
                    "This segment": spotlight_color,
                    "Other customers": "#e9edf5",
                },
            )
            share_fig.update_traces(
                textinfo="none",
                hovertemplate="%{label}: %{value:.1f}%<extra></extra>",
                marker=dict(line=dict(color="white", width=4)),
            )
            share_fig.update_layout(
                height=245,
                showlegend=False,
                margin=dict(l=5, r=5, t=8, b=5),
                paper_bgcolor="rgba(0,0,0,0)",
                annotations=[dict(
                    text=f"<b>{spotlight_row['CustomerShare']:.0f}%</b><br><span style='font-size:11px'>of customers</span>",
                    x=0.5, y=0.5, showarrow=False,
                    font=dict(size=22, color="#17233d", family="Manrope"),
                )],
            )
            st.plotly_chart(share_fig, use_container_width=True, config={"displayModeBar": False})
        with spotlight_right:
            spotlight_metrics = st.columns(2)
            spotlight_values = [
                ("CUSTOMERS", f"{int(spotlight_row['Customers']):,}", "People in this group"),
                ("AVERAGE SPEND", money(spotlight_row["AvgMonetary"]), "Per customer"),
                ("AVERAGE VISITS", f"{spotlight_row['AvgFrequency']:.1f}", "Orders per customer"),
                ("SPEND CONTRIBUTION", f"{spotlight_row['SpendShare']:.1f}%", "Share of all recorded spend"),
            ]
            for col, (label, value, detail) in zip(spotlight_metrics * 2, spotlight_values):
                col.markdown(
                    f'<div class="insight-card" style="border-top-color:{spotlight_color}">'
                    f'<div class="label">{label}</div><div class="value">{value}</div>'
                    f'<div class="detail">{detail}</div></div>',
                    unsafe_allow_html=True,
                )
            spotlight_medians = (
                segmented["Recency"].median(),
                segmented["Frequency"].median(),
                segmented["Monetary"].median(),
            )
            spotlight_explanation, spotlight_action = describe_cluster(
                spotlight_row, spotlight_medians
            )
            st.markdown(
                f'<div class="cluster-card" style="border-left-color:{spotlight_color};margin-top:12px">'
                f'<h4><span style="color:{spotlight_color}">●</span> {spotlight_segment}</h4>'
                f'<p>{spotlight_explanation}</p>'
                f'<p><b>Opportunity to explore:</b> {spotlight_action}</p></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        headline_cols = st.columns(4)
        headline_values = [
            ("CUSTOMERS GROUPED", f"{len(segmented):,}"),
            ("CLUSTERS FOUND", str(metrics["k"])),
            ("SILHOUETTE SCORE", safe_score(metrics["silhouette"])),
            ("MODEL INERTIA", f"{metrics['inertia']:,.1f}"),
        ]
        for col, (label, value) in zip(headline_cols, headline_values):
            col.markdown(
                f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',
                unsafe_allow_html=True,
            )

        st.write("")
        st.markdown("### 1. Customer cluster map")
        st.caption(
            "One dot represents one customer, not one transaction. Customers with similar RFM "
            "patterns tend to appear near one another. Use the legend to focus on a group; hover "
            "over a dot to inspect its RFM values."
        )

        hover_columns = [
            column for column in [
                "CustomerID", "Segment", "Recency", "Frequency", "Monetary",
                "CustomerType", "Residence", "Outlet", "CampusZone"
            ]
            if column in segmented.columns
        ]
        scatter = px.scatter(
            segmented,
            x="PCA1",
            y="PCA2",
            color="Segment",
            color_discrete_map=color_map,
            hover_data=hover_columns,
            template="plotly_white",
        )
        scatter.update_traces(
            marker=dict(size=10, opacity=0.84, line=dict(width=0.7, color="white"))
        )
        scatter.update_layout(
            height=550,
            margin=dict(l=12, r=15, t=15, b=12),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="white",
            legend_title_text="Customer cluster",
            xaxis_title="PCA component 1 · behaviour projection",
            yaxis_title="PCA component 2 · behaviour projection",
            hoverlabel=dict(namelength=-1),
        )
        st.plotly_chart(scatter, use_container_width=True)

        st.markdown(
            '<div class="note"><b>How to interpret the map:</b> PCA compresses the three RFM features '
            "into two dimensions so they can be drawn on a screen. The axes are not rupees, visits, "
            "or days. Closer dots indicate more similar scaled RFM profiles in this 2D projection; "
            "some separation from the original three-dimensional feature space is lost during projection.</div>",
            unsafe_allow_html=True,
        )

        st.write("")
        st.markdown("### 2. How the customer base is divided")
        st.caption(
            "The first chart shows the number of customers in each group. The second shows how much "
            "of all recorded customer spend comes from that group."
        )
        dist_left, dist_right = st.columns(2)
        with dist_left:
            count_fig = px.bar(
                profile,
                x="Customers",
                y="Segment",
                orientation="h",
                color="Segment",
                color_discrete_map=color_map,
                text=profile["CustomerShare"].map(lambda value: f"{value:.1f}%"),
                template="plotly_white",
            )
            count_fig.update_traces(textposition="outside", cliponaxis=False)
            count_fig.update_layout(
                height=330, showlegend=False, margin=dict(l=5, r=45, t=10, b=5),
                xaxis_title="Number of customers", yaxis_title="",
            )
            st.plotly_chart(count_fig, use_container_width=True)
        with dist_right:
            spend_fig = px.bar(
                profile,
                x="Segment",
                y="SpendShare",
                color="Segment",
                color_discrete_map=color_map,
                text=profile["SpendShare"].map(lambda value: f"{value:.1f}%"),
                template="plotly_white",
            )
            spend_fig.update_traces(textposition="outside", cliponaxis=False)
            spend_fig.update_layout(
                height=330, showlegend=False, margin=dict(l=5, r=12, t=10, b=5),
                xaxis_title="", yaxis_title="Share of total customer spend (%)",
                yaxis_ticksuffix="%",
            )
            st.plotly_chart(spend_fig, use_container_width=True)

        st.write("")
        st.markdown("### 3. Compare the behaviour of each cluster")
        st.caption(
            "These are average values per customer. Recency works in the opposite direction "
            "from Frequency and Monetary: fewer days since the last purchase means more recent activity."
        )
        rfm1, rfm2, rfm3 = st.columns(3)
        with rfm1:
            freq_fig = px.bar(
                profile, x="Segment", y="AvgFrequency", color="Segment",
                color_discrete_map=color_map, text_auto=".1f", template="plotly_white",
            )
            freq_fig.update_layout(
                title="Average visits / orders", height=350, showlegend=False,
                margin=dict(l=5, r=5, t=45, b=5), xaxis_title="", yaxis_title="Orders per customer",
            )
            st.plotly_chart(freq_fig, use_container_width=True)
        with rfm2:
            spend_avg_fig = px.bar(
                profile, x="Segment", y="AvgMonetary", color="Segment",
                color_discrete_map=color_map, text_auto=",.0f", template="plotly_white",
            )
            spend_avg_fig.update_layout(
                title="Average spend per customer", height=350, showlegend=False,
                margin=dict(l=5, r=5, t=45, b=5), xaxis_title="", yaxis_title="INR per customer",
            )
            st.plotly_chart(spend_avg_fig, use_container_width=True)
        with rfm3:
            recent_fig = px.bar(
                profile, x="Segment", y="AvgRecency", color="Segment",
                color_discrete_map=color_map, text_auto=".1f", template="plotly_white",
            )
            recent_fig.update_layout(
                title="Average days since last visit", height=350, showlegend=False,
                margin=dict(l=5, r=5, t=45, b=5), xaxis_title="", yaxis_title="Days · lower is better",
            )
            st.plotly_chart(recent_fig, use_container_width=True)

        st.write("")
        st.markdown("### 4. When and where customers spend")
        st.caption("Explore the rhythm of purchases and the outlets or categories contributing most to the filtered dataset.")
        trend_col, mix_col = st.columns([1.35, 1], gap="large")
        with trend_col:
            monthly = (
                raw.set_index("InvoiceDate")
                .resample("MS")
                .agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"))
                .reset_index()
            )
            monthly_fig = px.area(
                monthly, x="InvoiceDate", y="Revenue",
                color_discrete_sequence=["#536dff"], template="plotly_white",
            )
            monthly_fig.update_traces(
                line=dict(width=3), fill="tozeroy",
                hovertemplate="%{x|%b %Y}<br>Revenue: ₹%{y:,.0f}<extra></extra>",
            )
            monthly_fig.update_layout(
                title="Monthly revenue trend", height=350,
                margin=dict(l=8, r=8, t=45, b=8),
                xaxis_title="", yaxis_title="Recorded revenue (₹)",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
            )
            st.plotly_chart(monthly_fig, use_container_width=True)
        with mix_col:
            if "ProductCategory" in raw.columns and "Outlet" in raw.columns:
                mix_data = (
                    raw.groupby(["ProductCategory", "Outlet"], dropna=False)["Revenue"]
                    .sum().reset_index()
                )
                mix_fig = px.treemap(
                    mix_data,
                    path=["ProductCategory", "Outlet"],
                    values="Revenue",
                    color="Revenue",
                    color_continuous_scale=["#e6ebff", "#536dff"],
                    template="plotly_white",
                )
                mix_fig.update_layout(
                    title="Spend mix · category → outlet", height=350,
                    margin=dict(l=8, r=8, t=45, b=8),
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(mix_fig, use_container_width=True)
            elif "ProductCategory" in raw.columns:
                mix_data = raw.groupby("ProductCategory")["Revenue"].sum().reset_index()
                mix_fig = px.pie(
                    mix_data, names="ProductCategory", values="Revenue", hole=.58,
                    color_discrete_sequence=PALETTE, template="plotly_white",
                )
                mix_fig.update_layout(title="Spend by product category", height=350)
                st.plotly_chart(mix_fig, use_container_width=True)
            else:
                st.info("Add ProductCategory and Outlet columns to explore the spend mix treemap.")

        st.write("")
        st.markdown("### 5. Cluster profile table")
        st.caption(
            "A side-by-side summary of size, recency, frequency, average spend, and contribution "
            "to total customer spend."
        )
        table = profile[[
            "Segment", "Customers", "CustomerShare", "AvgRecency",
            "AvgFrequency", "AvgMonetary", "TotalSpend", "SpendShare"
        ]].rename(columns={
            "CustomerShare": "Customers (%)",
            "AvgRecency": "Avg. recency (days)",
            "AvgFrequency": "Avg. visits",
            "AvgMonetary": "Avg. spend (₹)",
            "TotalSpend": "Combined spend (₹)",
            "SpendShare": "Spend contribution (%)",
        })
        # Use native Streamlit column rendering instead of pandas Styler gradients.
        # This avoids requiring Matplotlib on Streamlit Community Cloud.
        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Customers (%)": st.column_config.ProgressColumn(
                    "Customers (%)", format="%.1f%%", min_value=0, max_value=100
                ),
                "Avg. recency (days)": st.column_config.NumberColumn(
                    "Avg. recency (days)", format="%.1f"
                ),
                "Avg. visits": st.column_config.NumberColumn(
                    "Avg. visits", format="%.1f"
                ),
                "Avg. spend (₹)": st.column_config.NumberColumn(
                    "Avg. spend (₹)", format="₹%.0f"
                ),
                "Combined spend (₹)": st.column_config.NumberColumn(
                    "Combined spend (₹)", format="₹%.0f"
                ),
                "Spend contribution (%)": st.column_config.ProgressColumn(
                    "Spend contribution (%)", format="%.1f%%", min_value=0, max_value=100
                ),
            },
        )

        st.write("")
        st.markdown("### 6. What each cluster means")
        st.caption(
            "The descriptions below compare each group's average behaviour with the median "
            "customer in the currently loaded dataset."
        )
        medians = (
            segmented["Recency"].median(),
            segmented["Frequency"].median(),
            segmented["Monetary"].median(),
        )
        for _, row in profile.iterrows():
            segment_name = str(row["Segment"])
            cluster_color = color_map[segment_name]
            explanation, action = describe_cluster(row, medians)
            customer_share = row["CustomerShare"]
            spend_share = row["SpendShare"]
            st.markdown(
                f'<div class="cluster-card" style="border-left-color:{cluster_color}">'
                f'<h4><span style="color:{cluster_color}">●</span> {segment_name}</h4>'
                f'<p><b>{int(row["Customers"]):,} customers</b> · {customer_share:.1f}% of customers · '
                f'{spend_share:.1f}% of total spend</p>'
                f'<p>{explanation}</p>'
                f'<p><b>Possible campus response:</b> {action}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.write("")
        st.markdown("### 7. What stands out in this dataset")
        largest = profile.loc[profile["Customers"].idxmax()]
        highest_spend = profile.loc[profile["AvgMonetary"].idxmax()]
        most_frequent = profile.loc[profile["AvgFrequency"].idxmax()]
        most_recent = profile.loc[profile["AvgRecency"].idxmin()]
        standout_cols = st.columns(4)
        standout_items = [
            ("LARGEST GROUP", largest["Segment"], f"{int(largest['Customers']):,} customers · {largest['CustomerShare']:.1f}% of base", color_map[str(largest["Segment"])]),
            ("HIGHEST AVG. SPEND", highest_spend["Segment"], f"{money(highest_spend['AvgMonetary'])} per customer", color_map[str(highest_spend["Segment"])]),
            ("MOST FREQUENT", most_frequent["Segment"], f"{most_frequent['AvgFrequency']:.1f} visits per customer", color_map[str(most_frequent["Segment"])]),
            ("MOST RECENTLY ACTIVE", most_recent["Segment"], f"{most_recent['AvgRecency']:.1f} days since last visit", color_map[str(most_recent["Segment"])]),
        ]
        for col, (label, value, detail, color) in zip(standout_cols, standout_items):
            col.markdown(
                f'<div class="insight-card" style="border-top-color:{color}">'
                f'<div class="label">{label}</div><div class="value">{value}</div>'
                f'<div class="detail">{detail}</div></div>',
                unsafe_allow_html=True,
            )

        with st.expander("How the machine-learning analysis works"):
            st.markdown(
                """
                **1. RFM preparation:** Transaction rows are combined into one record per customer. 
                Recency is measured in days, Frequency counts distinct invoices, and Monetary sums purchase value.

                **2. Scaling:** Frequency and Monetary are log-transformed, then all three features are standardised 
                so that a large currency scale does not dominate distance calculations.

                **3. K-Means:** The algorithm groups customers by similarity in the scaled RFM feature space. 
                The selected K controls how many groups it creates.

                **4. PCA:** Principal Component Analysis projects the three scaled features into two dimensions 
                for the cluster map. PCA is for visualisation here; it does not create the clusters.

                **5. Silhouette score:** A value closer to 1 generally indicates better-separated groups, 
                a value near 0 indicates overlapping groups, and a negative value can indicate poor assignments. 
                It is a diagnostic, not proof that the clusters are commercially useful.

                **Important:** Segment names are descriptive labels added after clustering. They are not 
                ground-truth customer types, and the possible actions are rule-based suggestions rather than 
                outputs from a separately trained marketing model.
                """
            )

        st.download_button(
            "Download full customer cluster analysis",
            segmented.to_csv(index=False).encode("utf-8"),
            "segmentiq_campus_cluster_analysis.csv",
            "text/csv",
        )
    else:
        st.error(
            "The clustering model could not be created. Check that the dataset has enough "
            "valid customers and transaction rows."
        )
        if st.session_state.get("model_error"):
            st.caption(st.session_state.model_error)

with customer_tab:
    st.markdown('<div class="section-kicker">INDIVIDUAL CUSTOMER PROFILE</div>', unsafe_allow_html=True)
    st.markdown("### Customer Explorer")
    st.write(
        "Find one campus customer, understand their purchase history, and see exactly "
        "which RFM cluster they belong to."
    )

    segmented = st.session_state.segmented
    raw = st.session_state.transactions.copy()
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
    raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]

    if segmented is None or segmented.empty:
        st.warning("Customer profiles appear after the segmentation model has run.")
    else:
        filter_col, search_col = st.columns([1, 1.5])
        with filter_col:
            segment_filter = st.selectbox(
                "Filter by customer cluster",
                ["All clusters"] + sorted(segmented["Segment"].astype(str).unique().tolist()),
                key="customer_segment_filter",
            )
        with search_col:
            customer_search = st.text_input(
                "Search customer ID",
                placeholder="Type a customer ID, e.g. NITR-0001",
                key="customer_id_search",
            )

        customer_list = segmented.copy()
        if segment_filter != "All clusters":
            customer_list = customer_list[
                customer_list["Segment"].astype(str) == segment_filter
            ]
        if customer_search.strip():
            customer_list = customer_list[
                customer_list["CustomerID"].astype(str).str.contains(
                    customer_search.strip(), case=False, regex=False
                )
            ]

        customer_list = customer_list.sort_values("Monetary", ascending=False)
        st.caption(f"{len(customer_list):,} customers match the selected filters.")

        if customer_list.empty:
            st.info("No customers match these filters. Try another ID or cluster.")
        else:
            visible_columns = [
                column for column in [
                    "CustomerID", "Segment", "Recency", "Frequency", "Monetary",
                    "Residence", "CustomerType", "Outlet", "CampusZone"
                ]
                if column in customer_list.columns
            ]
            st.dataframe(
                safe_display_frame(customer_list[visible_columns].head(100)),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Recency": st.column_config.NumberColumn("Days since last purchase", format="%.0f"),
                    "Frequency": st.column_config.NumberColumn("Visits / orders", format="%d"),
                    "Monetary": st.column_config.NumberColumn("Total spend", format="₹%.0f"),
                },
            )

            selected_customer = st.selectbox(
                "Open customer profile",
                customer_list["CustomerID"].astype(str).tolist(),
                format_func=lambda value: f"{value} · "
                + str(
                    customer_list.loc[
                        customer_list["CustomerID"].astype(str) == value, "Segment"
                    ].iloc[0]
                ),
                key="customer_profile_selector",
            )
            selected_profile = customer_list[
                customer_list["CustomerID"].astype(str) == str(selected_customer)
            ].iloc[0]

            st.markdown("#### Customer snapshot")
            customer_color = PALETTE[int(selected_profile["Cluster"]) % len(PALETTE)]
            snapshot_cols = st.columns(4)
            snapshot_values = [
                ("CUSTOMER ID", str(selected_customer)),
                ("CLUSTER", str(selected_profile["Segment"])),
                ("TOTAL SPEND", money(selected_profile["Monetary"])),
                ("VISITS / ORDERS", f"{int(selected_profile['Frequency']):,}"),
            ]
            for col, (label, value) in zip(snapshot_cols, snapshot_values):
                col.markdown(
                    f'<div class="insight-card" style="border-top-color:{customer_color}">'
                    f'<div class="label">{label}</div><div class="value">{value}</div></div>',
                    unsafe_allow_html=True,
                )

            extra_cols = [
                (label, column) for label, column in [
                    ("Residence", "Residence"),
                    ("Customer type", "CustomerType"),
                    ("Most common outlet", "Outlet"),
                    ("Campus zone", "CampusZone"),
                ]
                if column in selected_profile.index
            ]
            if extra_cols:
                detail_cols = st.columns(len(extra_cols))
                for col, (label, column) in zip(detail_cols, extra_cols):
                    col.metric(label, str(selected_profile[column]))

            customer_transactions = raw[
                raw["CustomerID"].astype(str) == str(selected_customer)
            ].copy()
            order_count = max(float(selected_profile["Frequency"]), 1)
            average_order_value = float(selected_profile["Monetary"]) / order_count
            average_units = (
                customer_transactions.groupby("InvoiceNo")["Quantity"].sum().mean()
                if not customer_transactions.empty else 0
            )
            rfm_cols = st.columns(3)
            rfm_cols[0].metric(
                "Recency",
                f"{float(selected_profile['Recency']):.0f} days",
                help="Lower means the customer purchased more recently.",
            )
            rfm_cols[1].metric(
                "Average order value",
                money(average_order_value),
            )
            rfm_cols[2].metric(
                "Average units per order",
                f"{average_units:.1f}",
            )

            # Percentile-based RFM radar: Recency is reversed so farther out means better.
            peer_rank = segmented[["Recency", "Frequency", "Monetary"]].rank(pct=True)
            peer_rank["Recency"] = 1 - peer_rank["Recency"]
            customer_rank = peer_rank.loc[
                segmented["CustomerID"].astype(str) == str(selected_customer)
            ].iloc[0]
            radar_frame = pd.DataFrame({
                "Signal": ["Recency strength", "Visit frequency", "Total spend"],
                "Relative score": [
                    float(customer_rank["Recency"]) * 100,
                    float(customer_rank["Frequency"]) * 100,
                    float(customer_rank["Monetary"]) * 100,
                ],
            })
            radar_fig = px.line_polar(
                radar_frame, r="Relative score", theta="Signal",
                line_close=True, range_r=[0, 100],
                color_discrete_sequence=[customer_color],
            )
            radar_fig.update_traces(
                fill="toself", opacity=.78, line=dict(width=3),
                hovertemplate="%{theta}: %{r:.0f}th percentile<extra></extra>",
            )
            radar_fig.update_layout(
                title="Customer behaviour fingerprint · relative percentile",
                height=360, margin=dict(l=35, r=35, t=55, b=25),
                paper_bgcolor="rgba(0,0,0,0)",
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(range=[0, 100], ticksuffix="%", gridcolor="#e8edf5"),
                    angularaxis=dict(gridcolor="#e8edf5"),
                ),
            )
            st.plotly_chart(radar_fig, use_container_width=True)
            st.caption("Percentile scores compare this customer with the currently filtered customer population. Recency is inverted: a higher score means a more recent purchase.")

            if not customer_transactions.empty:
                invoice_history = (
                    customer_transactions.groupby("InvoiceNo")
                    .agg(
                        InvoiceDate=("InvoiceDate", "min"),
                        Spend=("Revenue", "sum"),
                        Units=("Quantity", "sum"),
                    )
                    .reset_index()
                    .sort_values("InvoiceDate")
                )
                st.markdown("#### Purchase timeline")
                timeline = (
                    invoice_history.set_index("InvoiceDate")
                    .resample("MS")["Spend"].sum().reset_index()
                )
                timeline_fig = px.area(
                    timeline,
                    x="InvoiceDate",
                    y="Spend",
                    template="plotly_white",
                    color_discrete_sequence=[customer_color],
                )
                timeline_fig.update_traces(
                    line_width=3,
                    fill="tozeroy",
                    hovertemplate="%{x|%b %Y}<br>Spend: ₹%{y:,.0f}<extra></extra>",
                )
                timeline_fig.update_layout(
                    height=320,
                    margin=dict(l=5, r=5, t=10, b=5),
                    xaxis_title="",
                    yaxis_title="Monthly spend (₹)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="white",
                )
                st.plotly_chart(timeline_fig, use_container_width=True)

                history_columns = [
                    column for column in ["InvoiceNo", "InvoiceDate", "Spend", "Units"]
                    if column in invoice_history.columns
                ]
                st.markdown("#### Individual order history")
                st.dataframe(
                    safe_display_frame(
                        invoice_history[history_columns].sort_values(
                            "InvoiceDate", ascending=False
                        )
                    ),
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Spend": st.column_config.NumberColumn("Order value", format="₹%.0f"),
                        "InvoiceDate": st.column_config.DateColumn("Order date"),
                    },
                )
                st.download_button(
                    "Download this customer's order history",
                    invoice_history.to_csv(index=False).encode("utf-8"),
                    f"segmentiq_{selected_customer}_history.csv",
                    "text/csv",
                    key="download_customer_history",
                )


with cluster_tab:
    st.markdown('<div class="section-kicker">SEGMENT-LEVEL INVESTIGATION</div>', unsafe_allow_html=True)
    st.markdown("### Cluster Deep Dive")
    st.write(
        "Choose one cluster to inspect its size, RFM behaviour, spending contribution, "
        "outlet preferences, and highest-value customers. The comparisons always use the "
        "other clusters as context."
    )

    segmented = st.session_state.segmented
    raw = st.session_state.transactions.copy()
    raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
    raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]

    if segmented is None or segmented.empty:
        st.warning("Cluster details appear after the segmentation model has run.")
    else:
        profile = make_cluster_profile(segmented)
        color_map = {
            str(row["Segment"]): PALETTE[int(row["Cluster"]) % len(PALETTE)]
            for _, row in profile.iterrows()
        }
        selected_segment = st.selectbox(
            "Choose a customer cluster",
            profile["Segment"].astype(str).tolist(),
            key="deep_dive_segment",
        )
        selected_row = profile[profile["Segment"].astype(str) == selected_segment].iloc[0]
        selected_color = color_map[selected_segment]

        all_customer_count = max(int(profile["Customers"].sum()), 1)
        all_spend = max(float(profile["TotalSpend"].sum()), 1.0)
        customer_ids = set(
            segmented.loc[
                segmented["Segment"].astype(str) == selected_segment,
                "CustomerID"
            ].astype(str)
        )
        cluster_transactions = raw[
            raw["CustomerID"].astype(str).isin(customer_ids)
        ].copy()

        cluster_kpis = st.columns(4)
        cluster_values = [
            ("CUSTOMERS", f"{int(selected_row['Customers']):,}"),
            ("SHARE OF CUSTOMER BASE", f"{selected_row['CustomerShare']:.1f}%"),
            ("AVERAGE CUSTOMER SPEND", money(selected_row["AvgMonetary"])),
            ("CONTRIBUTION TO SPEND", f"{selected_row['SpendShare']:.1f}%"),
        ]
        for col, (label, value) in zip(cluster_kpis, cluster_values):
            col.markdown(
                f'<div class="kpi"><small>{label}</small><h2>{value}</h2></div>',
                unsafe_allow_html=True,
            )

        medians = (
            segmented["Recency"].median(),
            segmented["Frequency"].median(),
            segmented["Monetary"].median(),
        )
        explanation, action = describe_cluster(selected_row, medians)
        st.markdown(
            f'<div class="cluster-card" style="border-left-color:{selected_color};margin-top:16px">'
            f'<h4><span style="color:{selected_color}">●</span> {selected_segment}</h4>'
            f'<p>{explanation}</p><p><b>Possible campus response:</b> {action}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown("#### How this cluster compares with the others")
        st.caption(
            "Each chart shows the average for every cluster. The selected cluster is highlighted "
            "in its assigned colour."
        )
        compare_cols = st.columns(3)
        comparison_metrics = [
            ("AvgFrequency", "Average visits / orders", "Orders per customer", ".1f"),
            ("AvgMonetary", "Average spend", "₹ per customer", ",.0f"),
            ("AvgRecency", "Days since last purchase", "Days · lower is more recent", ".1f"),
        ]
        for col, (metric, title, axis_title, text_format) in zip(compare_cols, comparison_metrics):
            with col:
                comparison = profile.copy()
                comparison["Highlight"] = comparison["Segment"].apply(
                    lambda value: selected_segment if value == selected_segment else "Other clusters"
                )
                fig = px.bar(
                    comparison,
                    x="Segment",
                    y=metric,
                    color="Highlight",
                    color_discrete_map={
                        selected_segment: selected_color,
                        "Other clusters": "#c7cfdf",
                    },
                    text_auto=text_format,
                    template="plotly_white",
                )
                fig.update_layout(
                    title=title,
                    height=350,
                    showlegend=False,
                    margin=dict(l=5, r=5, t=45, b=5),
                    xaxis_title="",
                    yaxis_title=axis_title,
                )
                st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Behaviour fingerprint versus the campus average")
        overall = segmented[["Recency", "Frequency", "Monetary"]].mean()
        cluster_means = segmented.groupby("Segment")[["Recency", "Frequency", "Monetary"]].mean()
        relative = cluster_means.divide(overall.replace(0, 1), axis=1)
        relative.columns = ["Recency index", "Frequency index", "Spend index"]
        heat = px.imshow(
            relative,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale=["#f28b68", "#fff7f1", "#536dff"],
            zmin=0.4,
            zmax=1.8,
            labels=dict(x="Behaviour signal", y="Customer segment", color="Index"),
        )
        heat.update_layout(
            height=max(260, 95 * len(relative)),
            margin=dict(l=8, r=8, t=15, b=8),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(heat, use_container_width=True)
        st.caption("Index = segment average ÷ overall customer average. Values above 1 are higher than the filtered population average. Lower recency is better, so interpret that column in the opposite direction.")

        st.markdown("#### Where does this cluster spend?")
        mix_cols = st.columns(2)
        outlet_col = "Outlet" if "Outlet" in cluster_transactions.columns else None
        category_col = "ProductCategory" if "ProductCategory" in cluster_transactions.columns else None

        with mix_cols[0]:
            st.markdown("**Preferred campus outlets**")
            if outlet_col and not cluster_transactions.empty:
                outlet_mix = (
                    cluster_transactions.groupby(outlet_col)
                    .agg(
                        Orders=("InvoiceNo", "nunique"),
                        Spend=("Revenue", "sum"),
                    )
                    .reset_index()
                    .sort_values("Spend", ascending=False)
                    .head(8)
                )
                outlet_fig = px.bar(
                    outlet_mix, x="Spend", y=outlet_col, orientation="h",
                    color="Spend", color_continuous_scale=["#dbe2ff", selected_color],
                    text_auto=",.0f", template="plotly_white",
                )
                outlet_fig.update_layout(
                    height=340, coloraxis_showscale=False,
                    margin=dict(l=5, r=5, t=10, b=5),
                    xaxis_title="Recorded spend (₹)", yaxis_title="",
                )
                st.plotly_chart(outlet_fig, use_container_width=True)
            else:
                st.info("Outlet details are not available in this dataset.")

        with mix_cols[1]:
            st.markdown("**Product and purchase categories**")
            if category_col and not cluster_transactions.empty:
                category_mix = (
                    cluster_transactions.groupby(category_col)
                    .agg(
                        Orders=("InvoiceNo", "nunique"),
                        Spend=("Revenue", "sum"),
                    )
                    .reset_index()
                    .sort_values("Spend", ascending=False)
                    .head(8)
                )
                category_fig = px.bar(
                    category_mix, x="Spend", y=category_col, orientation="h",
                    color="Spend", color_continuous_scale=["#ffe3d8", "#f28b68"],
                    text_auto=",.0f", template="plotly_white",
                )
                category_fig.update_layout(
                    height=340, coloraxis_showscale=False,
                    margin=dict(l=5, r=5, t=10, b=5),
                    xaxis_title="Recorded spend (₹)", yaxis_title="",
                )
                st.plotly_chart(category_fig, use_container_width=True)
            else:
                st.info("Product-category details are not available in this dataset.")

        st.markdown("#### Top customers in this cluster")
        top_columns = [
            column for column in [
                "CustomerID", "Recency", "Frequency", "Monetary",
                "Residence", "CustomerType", "Outlet", "CampusZone"
            ]
            if column in segmented.columns
        ]
        top_customers = (
            segmented[segmented["Segment"].astype(str) == selected_segment]
            .sort_values("Monetary", ascending=False)[top_columns]
        )
        st.dataframe(
            safe_display_frame(top_customers.head(25)),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Recency": st.column_config.NumberColumn("Days since last purchase", format="%.0f"),
                "Frequency": st.column_config.NumberColumn("Visits / orders", format="%d"),
                "Monetary": st.column_config.NumberColumn("Total spend", format="₹%.0f"),
            },
        )
        st.download_button(
            "Download this cluster's customers",
            top_customers.to_csv(index=False).encode("utf-8"),
            "segmentiq_cluster_customers.csv",
            "text/csv",
            key="download_cluster_customers",
        )

with growth_tab:
    st.markdown('<div class="section-kicker">FROM CUSTOMER INSIGHT TO ACTION</div>', unsafe_allow_html=True)
    st.markdown("### Growth Playbook")
    st.write("Translate the segments into practical, testable engagement ideas. The scenario calculator below is illustrative planning arithmetic, not a trained response or revenue prediction.")

    segmented = st.session_state.segmented
    if segmented is None or segmented.empty:
        st.warning("Run the segmentation model to generate the growth playbook.")
    else:
        profile = make_cluster_profile(segmented)
        color_map = {
            str(row["Segment"]): PALETTE[int(row["Cluster"]) % len(PALETTE)]
            for _, row in profile.iterrows()
        }
        medians = (
            segmented["Recency"].median(),
            segmented["Frequency"].median(),
            segmented["Monetary"].median(),
        )
        action_rows = []
        for _, row in profile.iterrows():
            explanation, action = describe_cluster(row, medians)
            action_rows.append({
                "Segment": str(row["Segment"]),
                "Customers": int(row["Customers"]),
                "Customer share": float(row["CustomerShare"]),
                "Average spend": float(row["AvgMonetary"]),
                "Spend share": float(row["SpendShare"]),
                "Observed pattern": explanation,
                "Experiment idea": action,
            })
        action_frame = pd.DataFrame(action_rows)
        for _, row in action_frame.iterrows():
            color = color_map[row["Segment"]]
            st.markdown(
                f'<div class="cluster-card" style="border-left-color:{color}">'
                f'<h4><span style="color:{color}">●</span> {row["Segment"]}</h4>'
                f'<p><b>{row["Customers"]:,} customers</b> · {row["Customer share"]:.1f}% of base · '
                f'{row["Spend share"]:.1f}% of spend</p>'
                f'<p>{row["Observed pattern"]}</p>'
                f'<p><b>Experiment to test:</b> {row["Experiment idea"]}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown("### Campaign scenario calculator")
        st.caption("Choose a segment and adjust assumptions to estimate the scale of a hypothetical campaign.")
        scenario_left, scenario_right = st.columns([1, 1.15], gap="large")
        with scenario_left:
            scenario_segment = st.selectbox(
                "Target customer segment",
                action_frame["Segment"].tolist(),
                key="growth_scenario_segment",
            )
            target_row = action_frame[action_frame["Segment"] == scenario_segment].iloc[0]
            eligible = int(target_row["Customers"])
            reach_pct = st.slider("Expected reach (%)", 10, 100, 60, 5, key="growth_reach")
            response_pct = st.slider("Hypothetical response rate (%)", 1, 60, 12, 1, key="growth_response")
            incentive = st.number_input("Incentive cost per responding customer (₹)", min_value=0, max_value=5000, value=20, step=5, key="growth_incentive")
            order_lift = st.slider("Additional orders per responding customer", 1, 5, 1, key="growth_order_lift")
        reached = round(eligible * reach_pct / 100)
        responders = round(reached * response_pct / 100)
        incremental_orders = responders * order_lift
        average_order = (
            float(target_row["Average spend"]) / max(float(segmented.loc[segmented["Segment"] == scenario_segment, "Frequency"].mean()), 1)
        )
        gross_value = incremental_orders * average_order
        campaign_cost = responders * incentive
        net_scenario = gross_value - campaign_cost
        with scenario_right:
            scenario_metrics = st.columns(2)
            scenario_values = [
                ("CUSTOMERS REACHED", f"{reached:,}", "Based on reach assumption"),
                ("POTENTIAL RESPONDERS", f"{responders:,}", "Based on assumed response"),
                ("ILLUSTRATIVE GROSS VALUE", money(gross_value), "Additional orders × average order value"),
                ("VALUE AFTER INCENTIVES", money(net_scenario), "Before operating and fulfilment costs"),
            ]
            for col, (label, value, detail) in zip(scenario_metrics * 2, scenario_values):
                col.markdown(
                    f'<div class="insight-card"><div class="label">{label}</div>'
                    f'<div class="value">{value}</div><div class="detail">{detail}</div></div>',
                    unsafe_allow_html=True,
                )
            st.markdown(
                '<div class="note"><b>Interpretation:</b> These figures are scenario outputs from assumptions you control. '
                'They are not causal estimates, guaranteed uplift, or predictions of campaign performance. '
                'Run a small controlled experiment and compare with a holdout group before drawing conclusions.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("### Segment opportunity map")
        opportunity = action_frame.copy()
        opportunity["Opportunity size"] = opportunity["Customers"] * opportunity["Average spend"]
        opportunity_fig = px.scatter(
            opportunity,
            x="Customer share",
            y="Average spend",
            size="Customers",
            color="Segment",
            color_discrete_map=color_map,
            hover_name="Segment",
            hover_data={"Customers": True, "Spend share": ":.1f", "Opportunity size": ":,.0f"},
            template="plotly_white",
            size_max=55,
        )
        opportunity_fig.update_layout(
            height=430,
            xaxis_title="Share of customer base (%)",
            yaxis_title="Average spend per customer (₹)",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="white",
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(opportunity_fig, use_container_width=True)
        st.download_button(
            "Download growth playbook",
            action_frame.to_csv(index=False).encode("utf-8"),
            "segmentiq_growth_playbook.csv",
            "text/csv",
            key="download_growth_playbook",
        )


st.divider()
st.caption(
    "SegmentIQ · Campus-focused customer segmentation · Demo records are synthetic; "
    "upload authorised, anonymised campus data for real analysis."
)

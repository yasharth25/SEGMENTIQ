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
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f4f6fb; color: #17243b; }
    [data-testid="stSidebar"] { display: none; }
    .block-container { max-width: 1480px; padding-top: 1.25rem; padding-bottom: 2.7rem; }
    h1, h2, h3, h4 { font-family: 'Manrope', sans-serif; color: #17243b; letter-spacing: -.45px; }
    .hero {
        background: radial-gradient(circle at 88% 8%, #455c9a 0, #263b68 32%, #111b30 78%);
        padding: 27px 32px; border-radius: 22px; color: white; margin-bottom: 18px;
        box-shadow: 0 14px 36px #101a2e20;
    }
    .hero h1 { color: white; font-size: 2.2rem; margin: 0; }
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
    .section-kicker { color: #62718d; font-size: .74rem; font-weight: 800; letter-spacing: .11em; }
    .soft-panel {
        background: white; border: 1px solid #e7ebf2; border-radius: 15px;
        padding: 16px 18px; box-shadow: 0 5px 18px #1e2d4b08;
    }
    .definition-card {
        background: white; border: 1px solid #e7ebf2; border-radius: 14px;
        padding: 14px 16px; min-height: 116px;
    }
    .definition-card .term { font-size: .72rem; font-weight: 800; letter-spacing: .08em; color: #536dfe; }
    .definition-card .meaning { font-size: .86rem; color: #536078; margin-top: 5px; line-height: 1.45; }
    .insight-card {
        background: white; border: 1px solid #e7ebf2; border-radius: 14px;
        padding: 14px 16px; min-height: 112px; border-top: 4px solid #536dfe;
    }
    .insight-card .label { font-size: .69rem; color: #75829a; font-weight: 800; letter-spacing: .08em; }
    .insight-card .value { font-family: 'Manrope',sans-serif; color: #1d2d4b; font-weight: 800; font-size: 1.22rem; margin-top: 5px; }
    .insight-card .detail { color: #66738b; font-size: .8rem; margin-top: 3px; }
    .note {
        background: #eef1ff; border: 1px solid #dfe5ff; border-radius: 12px;
        padding: 12px 15px; color: #42527a; font-size: .88rem; line-height: 1.5;
    }
    .cluster-card {
        background: white; border: 1px solid #e7ebf2; border-radius: 15px;
        padding: 15px 17px; margin-bottom: 10px; border-left: 5px solid #536dfe;
    }
    .cluster-card h4 { margin: 0 0 7px; font-size: 1rem; }
    .cluster-card p { margin: 4px 0; color: #596780; font-size: .86rem; line-height: 1.45; }
    /* Navigation tabs styled as bold, elevated cards */
    div[data-testid="stTabs"] [role="tablist"] {
        display: flex; gap: 12px; border-bottom: 0 !important;
        background: transparent; padding: 7px 2px 14px;
    }
    div[data-testid="stTabs"] button[role="tab"] {
        flex: 1 1 0; justify-content: center; text-align: center;
        min-height: 58px; padding: 13px 18px;
        border: 1px solid #dce3f1 !important; border-radius: 14px !important;
        background: linear-gradient(180deg, #ffffff 0%, #f7f9ff 100%) !important;
        color: #43516c !important; font-weight: 800 !important;
        font-size: .96rem !important; letter-spacing: .01em;
        box-shadow: 0 5px 16px rgba(25, 42, 76, .07);
        transition: transform .16s ease, box-shadow .16s ease, background .16s ease;
    }
    div[data-testid="stTabs"] button[role="tab"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 9px 22px rgba(35, 58, 105, .13);
        border-color: #aab8ee !important;
    }
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
        color: #ffffff !important;
        background: linear-gradient(115deg, #253a68 0%, #536dfe 100%) !important;
        border: 1px solid #4059ce !important;
        box-shadow: 0 9px 22px rgba(67, 91, 212, .24);
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        display: none !important;
    }
    div[data-testid="stTabs"] [role="tabpanel"] {
        padding-top: 1.2rem;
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

raw = st.session_state.transactions.copy()
raw["InvoiceDate"] = pd.to_datetime(raw["InvoiceDate"], errors="coerce")
raw["Revenue"] = raw["Quantity"] * raw["UnitPrice"]

# Fit the default model at startup so the cluster analysis is visible immediately.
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
      <div class="hero-tag">CAMPUS CUSTOMER INTELLIGENCE</div>
      <h1>SegmentIQ <span style="color:#ffb18f">◈</span></h1>
      <p>Understand campus purchasing behaviour through customer clusters, RFM analysis, and clear visual explanations.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

segments_tab, customer_tab, cluster_tab = st.tabs([
    "◉  CAMPUS SEGMENTS",
    "◎  CUSTOMER EXPLORER",
    "◈  CLUSTER DEEP DIVE",
])

with segments_tab:
    raw = st.session_state.transactions.copy()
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
        st.markdown("### 4. Cluster profile table")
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
        st.markdown("### 5. What each cluster means")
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
        st.markdown("### 6. What stands out in this dataset")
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

st.divider()
st.caption(
    "SegmentIQ · Campus-focused customer segmentation · Demo records are synthetic; "
    "upload authorised, anonymised campus data for real analysis."
)

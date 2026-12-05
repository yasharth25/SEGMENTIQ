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

segments_tab, data_tab = st.tabs(["◉ Campus Segments", "▤ Transactions & Data"])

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

with data_tab:
    st.markdown("### Campus transaction data")
    st.caption(
        "The bundled records are fictional campus-style demo data. They are not actual "
        "NIT Rourkela student, staff, or vendor records."
    )

    uploaded = st.file_uploader(
        "Upload your own transaction CSV",
        type=["csv"],
        help=(
            "Required: InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID. "
            "Optional: CampusZone, Outlet, Residence, CustomerType, PaymentMethod, ProductCategory."
        ),
    )
    load_col, reset_col = st.columns(2)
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
            uploaded.seek(0)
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

    data = st.session_state.transactions.copy()
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
    data["Revenue"] = data["Quantity"] * data["UnitPrice"]

    metric_cols = st.columns(4)
    metric_cols[0].metric("Transaction rows", f"{len(data):,}")
    metric_cols[1].metric("Customers", f"{data['CustomerID'].nunique():,}")
    metric_cols[2].metric("Outlets", f"{data['Outlet'].nunique():,}" if "Outlet" in data else "—")
    metric_cols[3].metric("Missing customer IDs", f"{data['CustomerID'].isna().sum():,}")

    # Convert pandas nullable string columns to regular Python strings before
    # handing the frame to Streamlit/Arrow for display.
    display_data = data.head(500).copy()
    for column in display_data.columns:
        if str(display_data[column].dtype) == "string":
            display_data[column] = display_data[column].astype(object)
    st.dataframe(display_data, use_container_width=True, hide_index=True)
    st.download_button(
        "Download current transactions",
        data.to_csv(index=False).encode("utf-8"),
        "segmentiq_campus_transactions.csv",
        "text/csv",
    )

    st.markdown("**Required CSV format**")
    st.code(
        "InvoiceNo, Quantity, InvoiceDate, UnitPrice, CustomerID\n"
        "NTR-000001, 2, 2026-10-12, 75, NITR-0001",
        language="csv",
    )
    st.caption(
        "Optional campus fields: CampusZone, Outlet, Residence, CustomerType, "
        "PaymentMethod, ProductCategory. Monetary values are assumed to be in INR. "
        "Use anonymised customer IDs and only data you are authorised to analyse."
    )

st.divider()
st.caption(
    "SegmentIQ · Campus-focused customer segmentation · Demo records are synthetic; "
    "upload authorised, anonymised campus data for real analysis."
)

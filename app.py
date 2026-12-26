
from pathlib import Path
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================================================
# BANKING THROUGH DATA ANALYTICS
# HBL AND PAKISTAN BANKING SECTOR | 2025
# =========================================================

st.set_page_config(
    page_title="Banking Analytics | HBL 2025",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).resolve().parent

SOURCE_FILENAME = "Member2_Banking_Data_Analytics_2025.xlsx"
ANALYSIS_FILENAME = "Member3_Banking_Analysis_2025.xlsx"


# =========================================================
# PROFESSIONAL DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
}

[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3 {
    color: #142d4e;
}

.hero {
    background: linear-gradient(120deg, #10243e, #1f5278, #087e83);
    padding: 30px;
    border-radius: 16px;
    color: white;
    margin-bottom: 20px;
}

.hero h1 {
    color: white;
    font-size: 32px;
    margin-bottom: 5px;
}

.hero p {
    color: #e5f3f5;
    font-size: 15px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 17px;
    border-radius: 12px;
    border: 1px solid #e3eaf1;
    box-shadow: 0 3px 12px rgba(20,45,78,0.05);
}

div[data-testid="stMetricLabel"] {
    color: #61748a;
}

div[data-testid="stMetricValue"] {
    color: #142d4e;
}

.insight {
    background: white;
    border-left: 5px solid #087e83;
    border-radius: 8px;
    padding: 15px;
    margin: 10px 0;
    color: #263b50;
}

.small-note {
    color: #64748b;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data
def read_excel(data):
    return pd.read_excel(
        BytesIO(data),
        sheet_name=None
    )


def locate_workbook(filename):
    """Find a workbook in the app folder or any repository subfolder."""
    direct_path = BASE / filename
    if direct_path.is_file():
        return direct_path

    # Streamlit Cloud runs on a case-sensitive filesystem, so compare
    # filenames without relying on capitalization.
    for candidate in BASE.rglob("*"):
        if not candidate.is_file():
            continue
        if ".git" in candidate.parts or ".venv" in candidate.parts:
            continue
        if candidate.name.lower() == filename.lower():
            return candidate

    return None


def load_file(uploaded, filename):
    """Prefer a manual upload; otherwise load the workbook from GitHub."""
    if uploaded is not None:
        return read_excel(uploaded.getvalue())

    path = locate_workbook(filename)
    if path is not None:
        return read_excel(path.read_bytes())

    return {}


st.sidebar.title("🏦 Banking Analytics")
st.sidebar.caption("HBL & Pakistan Banking Sector | 2025")

st.sidebar.divider()

st.sidebar.subheader("Data Workbooks")

source_upload = st.sidebar.file_uploader(
    "Source Data Workbook",
    type=["xlsx"]
)

analysis_upload = st.sidebar.file_uploader(
    "Analysis Results Workbook",
    type=["xlsx"]
)

source_data = load_file(source_upload, SOURCE_FILENAME)
analysis_data = load_file(analysis_upload, ANALYSIS_FILENAME)

if source_data:
    st.sidebar.success("Source data loaded")
else:
    st.sidebar.error("Source data workbook not found")

if analysis_data:
    st.sidebar.success("Analysis results loaded")
else:
    st.sidebar.error("Analysis workbook not found")


if not source_data and not analysis_data:
    st.title("Banking Analytics Dashboard")
    st.error(
        "No project workbooks were found. Add the Excel files to this "
        "GitHub repository (beside app.py or in a subfolder), or upload "
        "them using the sidebar."
    )
    st.stop()


# =========================================================
# WORKSHEET ACCESS
# =========================================================

def sheet(book, name):
    if name not in book:
        return pd.DataFrame()

    df = book[name].copy()

    df.columns = [
        str(c).strip()
        for c in df.columns
    ]

    df = df.loc[
        :,
        ~df.columns.str.match(
            r"^Unnamed|^index$",
            case=False
        )
    ]

    return df


hbl_fin = sheet(source_data, "HBL Clean Financial")
hbl_digital = sheet(source_data, "HBL Clean Digital")

sbp_sector = sheet(source_data, "SBP Sector Clean")
sbp_payments = sheet(source_data, "SBP Digital Payments")
sbp_branchless = sheet(source_data, "SBP Branchless 2025")
sbp_users = sheet(source_data, "SBP Digital Users")

hbl_kpis = sheet(analysis_data, "HBL KPI Calculations")
hbl_channels = sheet(analysis_data, "HBL Digital Channels")
sbp_analysis = sheet(analysis_data, "SBP Payment Analysis")
branch_analysis = sheet(analysis_data, "Branchless Banking")
findings = sheet(analysis_data, "Findings & Limitations")
summary = sheet(analysis_data, "Analysis Summary")


# =========================================================
# SAFE DATA EXTRACTION
# =========================================================

def get_value(df, key_column, key, value_column):

    if df.empty:
        return None

    if key_column not in df.columns:
        return None

    if value_column not in df.columns:
        return None

    match = df[
        df[key_column].astype(str).str.strip().str.lower()
        == key.lower()
    ]

    if match.empty:
        return None

    value = pd.to_numeric(
        match.iloc[0][value_column],
        errors="coerce"
    )

    if pd.isna(value):
        return None

    return float(value)


def get_summary(key):

    return get_value(
        summary,
        "Metric / finding",
        key,
        "Result"
    )


def get_financial(key):

    return get_value(
        hbl_fin,
        "Metric",
        key,
        "Value (PKR billion)"
    )


def fmt_bn(value):

    if value is None:
        return "N/A"

    return f"PKR {value:,.2f} bn"


def fmt_pct(value):

    if value is None:
        return "N/A"

    return f"{value:.2f}%"


def make_chart(fig, height=400):

    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=55, b=30),
        font=dict(
            family="Arial",
            color="#263b50"
        ),
        paper_bgcolor="white",
        plot_bgcolor="white",
        title_font_size=17
    )

    fig.update_xaxes(showgrid=False)

    fig.update_yaxes(
        gridcolor="#e8edf3",
        zeroline=False
    )

    return fig


def show_table(df, message="Data not available"):

    if df.empty:
        st.info(message)
    else:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


def insight(message):

    st.markdown(
        f'<div class="insight">{message}</div>',
        unsafe_allow_html=True
    )


# =========================================================
# EXTRACT PROJECT INDICATORS
# =========================================================

assets = get_financial("Total assets")
deposits = get_financial("Total deposits")
advances = get_financial("Advances")
investments = get_financial("Investments")
pat = get_financial("Profit after taxation")
revenue = get_financial("Total revenue")

adv_dep = get_summary("HBL advances / deposits")
inv_dep = get_summary("HBL investments / deposits")

digital_volume = get_summary(
    "SBP digital share of retail payment volume"
)

digital_value = get_summary(
    "SBP digital share of retail payment value"
)

active_ratio = get_summary(
    "Branchless active-account ratio"
)


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>Banking Through Data Analytics</h1>
    <p>
        A Real-World Case Study of Customer Behaviour,
        Financial Trends and Banking Performance
    </p>
    <p>
        HBL & Pakistan Banking Sector | Study Period: 2025
    </p>
</div>
""", unsafe_allow_html=True)


st.caption(
    "Developed using Python, Pandas, Plotly and Streamlit"
)


# =========================================================
# NAVIGATION
# =========================================================

pages = [
    "Executive Overview",
    "HBL Financial Performance",
    "Digital Banking & Payments",
    "Branchless Banking",
    "SBP Banking Sector",
    "Key Findings & Limitations",
    "Data Explorer"
]

page = st.sidebar.radio(
    "Dashboard Navigation",
    pages
)


# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================================================

if page == "Executive Overview":

    st.header("Executive Overview")

    st.write(
        "A summary of HBL's financial performance and "
        "Pakistan's banking and digital payment activity during 2025."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "HBL Total Assets",
        fmt_bn(assets)
    )

    c2.metric(
        "HBL Total Deposits",
        fmt_bn(deposits)
    )

    c3.metric(
        "HBL Profit After Tax",
        fmt_bn(pat)
    )

    c4.metric(
        "SBP Digital Payment Share",
        fmt_pct(digital_volume)
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("HBL Financial Position")

        if not hbl_fin.empty:

            selected = [
                "Total assets",
                "Total deposits",
                "Advances",
                "Investments"
            ]

            data = hbl_fin[
                hbl_fin["Metric"].isin(selected)
            ].copy()

            fig = px.bar(
                data,
                x="Metric",
                y="Value (PKR billion)",
                color="Metric",
                text_auto=".1f",
                title="Selected Financial Indicators"
            )

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Financial data unavailable.")

    with right:

        st.subheader("Project Coverage")

        st.markdown("""
        **HBL Analysis**

        - Financial position
        - Deposits and advances
        - Profitability
        - Digital banking channels

        **SBP Analysis**

        - Banking sector indicators
        - Digital payment activity
        - Branchless banking
        - Financial access
        """)

    st.divider()

    st.subheader("Project Objectives")

    a, b, c = st.columns(3)

    a.info(
        "**Financial Analysis**\n\n"
        "Understand the financial position and profitability of HBL."
    )

    b.info(
        "**Digital Banking**\n\n"
        "Explore digital transaction channels and payment trends."
    )

    c.info(
        "**Banking Sector**\n\n"
        "Examine national banking and branchless banking indicators."
    )

    st.warning(
        "HBL data represent one bank, whereas SBP data represent "
        "sector-level or national aggregates. These datasets have "
        "different reporting scopes."
    )


# =========================================================
# PAGE 2: HBL FINANCIAL PERFORMANCE
# =========================================================

elif page == "HBL Financial Performance":

    st.header("HBL Financial Performance")

    st.caption(
        "All financial amounts are expressed in PKR billion."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Assets", fmt_bn(assets))
    c2.metric("Total Deposits", fmt_bn(deposits))
    c3.metric("Advances / Deposits", fmt_pct(adv_dep))
    c4.metric("Investments / Deposits", fmt_pct(inv_dep))

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "Balance Sheet",
        "Profitability",
        "Calculated KPIs"
    ])

    with tab1:

        st.subheader("HBL Balance Sheet")

        if not hbl_fin.empty:

            names = [
                "Total assets",
                "Total deposits",
                "Advances",
                "Investments",
                "Borrowings",
                "Total equity"
            ]

            data = hbl_fin[
                hbl_fin["Metric"].isin(names)
            ].copy()

            fig = px.bar(
                data,
                x="Metric",
                y="Value (PKR billion)",
                color="Metric",
                text_auto=".1f",
                title="HBL Financial Position"
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

            show_table(data)

        else:
            st.info("HBL financial data unavailable.")

    with tab2:

        st.subheader("Revenue and Profitability")

        if not hbl_fin.empty:

            names = [
                "Total revenue",
                "Total expenditure",
                "Operating profit",
                "Profit before taxation",
                "Profit after taxation",
                "Provisions"
            ]

            data = hbl_fin[
                hbl_fin["Metric"].isin(names)
            ].copy()

            fig = px.bar(
                data,
                x="Metric",
                y="Value (PKR billion)",
                color="Metric",
                text_auto=".1f",
                title="Revenue and Profitability Indicators"
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

            show_table(data)

        st.caption(
            "Profit after tax divided by revenue is a derived "
            "margin-like ratio, not ROA or ROE."
        )

    with tab3:

        st.subheader("Calculated Financial Indicators")

        show_table(hbl_kpis)

        if not hbl_kpis.empty:

            if "Result (%)" in hbl_kpis.columns:

                fig = px.bar(
                    hbl_kpis,
                    x="KPI",
                    y="Result (%)",
                    color="KPI",
                    text_auto=".2f",
                    title="HBL Financial Ratios"
                )

                fig.update_layout(
                    showlegend=False,
                    xaxis_tickangle=-25
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True
                )


# =========================================================
# PAGE 3: DIGITAL BANKING AND PAYMENTS
# =========================================================

elif page == "Digital Banking & Payments":

    st.header("Digital Banking & Payment Trends")

    st.write(
        "This section explores HBL's digital channels and "
        "Pakistan's national retail payment trends."
    )

    c1, c2, c3 = st.columns(3)

    headline = get_value(
        hbl_digital,
        "Metric",
        "Total digital transactions (headline)",
        "Value"
    )

    c1.metric(
        "HBL Digital Transactions",
        f"{headline:,.0f} million"
        if headline is not None else "N/A"
    )

    c2.metric(
        "SBP Digital Volume Share",
        fmt_pct(digital_volume)
    )

    c3.metric(
        "SBP Digital Value Share",
        fmt_pct(digital_value)
    )

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "HBL Channels",
        "SBP Payment Trends",
        "Digital Users"
    ])

    with tab1:

        st.subheader("HBL Digital Channel Distribution")

        if not hbl_channels.empty:

            data = hbl_channels.copy()

            if "Channel" in data.columns:

                data = data[
                    ~data["Channel"].astype(str).str.contains(
                        "Total|headline|discrepancy",
                        case=False,
                        na=False
                    )
                ]

            if "Transactions (million)" in data.columns:

                fig = px.bar(
                    data,
                    x="Channel",
                    y="Transactions (million)",
                    color="Channel",
                    text_auto=".0f",
                    title="HBL Transactions by Channel"
                )

                fig.update_layout(
                    showlegend=False,
                    xaxis_tickangle=-20
                )

                st.plotly_chart(
                    make_chart(fig),
                    use_container_width=True
                )

                pie = px.pie(
                    data,
                    names="Channel",
                    values="Transactions (million)",
                    hole=0.45,
                    title="HBL Digital Channel Mix"
                )

                st.plotly_chart(
                    make_chart(pie),
                    use_container_width=True
                )

            show_table(data)

        else:
            st.info("HBL channel analysis unavailable.")

        st.warning(
            "The listed HBL channel components total 1,965 million, "
            "while the reported headline is 1,964 million. "
            "The discrepancy is retained for transparency."
        )

    with tab2:

        st.subheader("SBP Retail Payment Trends")

        if not sbp_analysis.empty:

            show_table(sbp_analysis)

            if "Category" in sbp_analysis.columns:

                retail = sbp_analysis[
                    sbp_analysis["Category"].isin([
                        "Digital transactions",
                        "OTC transactions"
                    ])
                ].copy()

                if not retail.empty:

                    fig = px.pie(
                        retail,
                        names="Category",
                        values="Volume (million)",
                        hole=0.45,
                        title="Retail Payment Volume Distribution"
                    )

                    st.plotly_chart(
                        make_chart(fig),
                        use_container_width=True
                    )

                    fig2 = px.bar(
                        retail,
                        x="Category",
                        y="Value (PKR trillion)",
                        color="Category",
                        text_auto=".0f",
                        title="Retail Payment Value"
                    )

                    fig2.update_layout(showlegend=False)

                    st.plotly_chart(
                        make_chart(fig2),
                        use_container_width=True
                    )

        else:
            st.info("SBP payment analysis unavailable.")

        insight(
            "Digital payment volume share and digital payment value "
            "share measure different aspects of payment activity."
        )

    with tab3:

        st.subheader("Digital Access Indicators")

        show_table(sbp_users)

        if (
            not sbp_users.empty
            and "Metric" in sbp_users.columns
            and "Reported value" in sbp_users.columns
        ):

            fig = px.bar(
                sbp_users,
                x="Metric",
                y="Reported value",
                color="Metric",
                text_auto=".0f",
                title="SBP Digital User Indicators"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_tickangle=-25
            )

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

        st.caption(
            "Different user categories may overlap and must not "
            "be added together as unique individuals."
        )


# =========================================================
# PAGE 4: BRANCHLESS BANKING
# =========================================================

elif page == "Branchless Banking":

    st.header("Branchless Banking Analysis")

    st.caption(
        "SBP national branchless banking indicators for 2025."
    )

    total_accounts = get_value(
        branch_analysis,
        "Indicator",
        "Total accounts",
        "Value"
    )

    active_accounts = get_value(
        branch_analysis,
        "Indicator",
        "Active accounts",
        "Value"
    )

    agents = get_value(
        branch_analysis,
        "Indicator",
        "Agents",
        "Value"
    )

    transaction_count = get_value(
        branch_analysis,
        "Indicator",
        "Transactions",
        "Value"
    )

    transaction_value = get_value(
        branch_analysis,
        "Indicator",
        "Transaction value",
        "Value"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Accounts",
        f"{total_accounts:.3f} million"
        if total_accounts is not None else "N/A"
    )

    c2.metric(
        "Active Accounts",
        f"{active_accounts:.3f} million"
        if active_accounts is not None else "N/A"
    )

    c3.metric(
        "Active Account Ratio",
        fmt_pct(active_ratio)
    )

    c4.metric(
        "Agents",
        f"{agents:,.0f}"
        if agents is not None else "N/A"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Account Activity")

        if (
            total_accounts is not None
            and active_accounts is not None
        ):

            remaining = max(
                total_accounts - active_accounts,
                0
            )

            account_data = pd.DataFrame({
                "Status": [
                    "Active Accounts",
                    "Remaining Accounts"
                ],
                "Accounts": [
                    active_accounts,
                    remaining
                ]
            })

            fig = px.pie(
                account_data,
                names="Status",
                values="Accounts",
                hole=0.45,
                title="Branchless Banking Account Status"
            )

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

    with right:

        st.subheader("Transaction Activity")

        if transaction_count is not None:

            transaction_data = pd.DataFrame({
                "Indicator": ["Transactions"],
                "Value": [transaction_count]
            })

            fig = px.bar(
                transaction_data,
                x="Indicator",
                y="Value",
                text_auto=".1f",
                title="Branchless Banking Transactions"
            )

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

    st.subheader("Detailed Branchless Banking Data")

    show_table(branch_analysis)

    insight(
        "Approximately 44.17% of reported branchless banking "
        "accounts were active. An account is not necessarily "
        "equivalent to one unique individual."
    )


# =========================================================
# PAGE 5: SBP BANKING SECTOR
# =========================================================

elif page == "SBP Banking Sector":

    st.header("Pakistan Banking Sector")

    st.caption(
        "Selected indicators from the SBP Financial Stability Review 2025."
    )

    def sector_value(key):

        return get_value(
            sbp_sector,
            "Metric",
            key,
            "Value"
        )

    sector_assets = sector_value("Total assets")
    sector_deposits = sector_value("Deposits")

    car = sector_value(
        "Risk-weighted capital adequacy ratio (CAR)"
    )

    npl = sector_value("NPLs / total loans")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Sector Assets",
        fmt_bn(sector_assets)
    )

    c2.metric(
        "Sector Deposits",
        fmt_bn(sector_deposits)
    )

    c3.metric(
        "Capital Adequacy Ratio",
        fmt_pct(car)
    )

    c4.metric(
        "NPLs / Total Loans",
        fmt_pct(npl)
    )

    st.divider()

    if not sbp_sector.empty:

        st.subheader("Banking Sector Financial Position")

        balance_names = [
            "Total assets",
            "Deposits",
            "Advances (net)",
            "Investments (net)",
            "Borrowings from financial institutions"
        ]

        data = sbp_sector[
            sbp_sector["Metric"].isin(balance_names)
        ].copy()

        fig = px.bar(
            data,
            x="Metric",
            y="Value",
            color="Metric",
            text_auto=".0f",
            title="Selected Banking Sector Indicators"
        )

        fig.update_layout(
            showlegend=False,
            xaxis_tickangle=-20
        )

        st.plotly_chart(
            make_chart(fig),
            use_container_width=True
        )

        st.subheader("Prudential and Profitability Indicators")

        ratio_names = [
            "Risk-weighted capital adequacy ratio (CAR)",
            "NPLs / total loans",
            "Provision / NPLs",
            "ROA before tax",
            "ROA after tax",
            "ROE before tax",
            "ROE after tax",
            "Advances / deposits"
        ]

        ratios = sbp_sector[
            sbp_sector["Metric"].isin(ratio_names)
        ].copy()

        if not ratios.empty:

            fig = px.bar(
                ratios,
                x="Metric",
                y="Value",
                color="Metric",
                text_auto=".1f",
                title="Selected Sector Ratios"
            )

            fig.update_layout(
                showlegend=False,
                xaxis_tickangle=-30
            )

            st.plotly_chart(
                make_chart(fig),
                use_container_width=True
            )

        show_table(sbp_sector)

    else:
        st.info("SBP sector dataset unavailable.")


# =========================================================
# PAGE 6: KEY FINDINGS AND LIMITATIONS
# =========================================================

elif page == "Key Findings & Limitations":

    st.header("Key Findings & Analytical Insights")

    st.subheader("1. HBL Financial Position")

    insight(
        f"HBL advances-to-deposits ratio is approximately "
        f"{fmt_pct(adv_dep)}."
    )

    insight(
        f"HBL investments-to-deposits ratio is approximately "
        f"{fmt_pct(inv_dep)}."
    )

    st.subheader("2. Digital Banking Growth")

    insight(
        f"Digital payments account for approximately "
        f"{fmt_pct(digital_volume)} of retail payment volume "
        "in the SBP dataset."
    )

    insight(
        f"Digital payments represent approximately "
        f"{fmt_pct(digital_value)} of retail payment value."
    )

    st.subheader("3. Branchless Banking")

    insight(
        f"The active branchless account ratio is approximately "
        f"{fmt_pct(active_ratio)}."
    )

    st.subheader("4. Data Quality Observation")

    st.warning(
        "HBL reports 1,964 million total digital transactions, "
        "while the listed components sum to 1,965 million. "
        "The difference is documented rather than silently corrected."
    )

    st.divider()

    st.subheader("Data Limitations")

    st.markdown("""
    - The study uses publicly available aggregate data.
    - Individual customer transaction records are not available.
    - Individual customer behaviour and segmentation cannot be established.
    - HBL data describe one bank, while SBP data describe the wider sector.
    - HBL and SBP indicators should not be treated as directly equivalent.
    - Some digital user categories may overlap.
    - All extracted figures should be checked against the original reports.
    """)

    st.subheader("Source Register")

    show_table(sheet(source_data, "Source Register"))

    st.markdown("""
    **Primary sources**

    - [HBL Annual Accounts and Reports](https://www.hbl.com/investor-relations/annual-accounts)
    - [SBP Financial Stability Review 2025](https://www.sbp.org.pk/FSR/2025/Complete%20FSR%202025.pdf)
    """)

    st.subheader("Key Analysis Findings")

    show_table(findings)


# =========================================================
# PAGE 7: DATA EXPLORER
# =========================================================

elif page == "Data Explorer":

    st.header("Dataset Explorer")

    st.write(
        "Explore the original project worksheets and inspect "
        "their columns, records and missing values."
    )

    workbooks = {
        "Source Data Workbook": source_data,
        "Analysis Results Workbook": analysis_data
    }

    selected_book = st.selectbox(
        "Select Workbook",
        list(workbooks.keys())
    )

    book = workbooks[selected_book]

    if book:

        selected_sheet = st.selectbox(
            "Select Worksheet",
            list(book.keys())
        )

        df = sheet(book, selected_sheet)

        st.subheader(selected_sheet)

        a, b, c = st.columns(3)

        a.metric("Rows", len(df))
        b.metric("Columns", len(df.columns))

        missing = int(df.isna().sum().sum())

        c.metric("Missing Values", missing)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Worksheet as CSV",
            data=df.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name=selected_sheet.replace(
                " ", "_"
            ) + ".csv",
            mime="text/csv"
        )

        with st.expander("Data Quality Profile"):

            profile = pd.DataFrame({
                "Column": df.columns,
                "Data Type": [
                    str(df[col].dtype)
                    for col in df.columns
                ],
                "Missing Values": [
                    int(df[col].isna().sum())
                    for col in df.columns
                ],
                "Unique Values": [
                    int(df[col].nunique())
                    for col in df.columns
                ]
            })

            st.dataframe(
                profile,
                use_container_width=True,
                hide_index=True
            )

    else:

        st.warning("Selected workbook has no readable data.")


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:12px; color:#64748b;">
    <b>Banking Through Data Analytics</b><br>
    HBL & Pakistan Banking Sector | 2025<br>
    Academic Data Analytics Project
</div>
""", unsafe_allow_html=True)

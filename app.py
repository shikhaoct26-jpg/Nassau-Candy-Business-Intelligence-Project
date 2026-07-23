import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Nassau Candy Dashboard",
    page_icon="🍬",
    layout="wide"
)
st.markdown("""
<style>

.main .block-container{
    max-width:98%;
    padding-left:2rem;
    padding-right:2rem;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

/* Hide Streamlit header */
header {
    visibility: hidden;
}

/* Hide sidebar collapse button */
[data-testid="collapsedControl"] {
    display: none;
}

/* Reduce top padding */
.block-container {
    padding-top: 1rem;
    padding-bottom: 2rem;
}

</style>
""", unsafe_allow_html=True)

st.sidebar.title("📊 Nassau Candy Dashboard")

# Read Dataset
@st.cache_data
def load_data():
    return pd.read_csv("data/Nassau_Candy_Processed.csv")

df = load_data()

st.sidebar.divider()
page = st.sidebar.radio(
    "📂 Dashboard Navigation",
    [
        "🏠 Dashboard Overview",
        "📈 Product Profitability",
        "🏢 Division Performance",
        "📉 Cost vs Margin",
        "📊 Profit Concentration"
    ]
)
st.sidebar.divider()

#Create Sidebar Header
st.sidebar.header("🔎 Dashboard Filters")

#Division Filter
division = st.sidebar.multiselect(
    "Select Division",
    options=sorted(df["Division"].unique()),
    default=sorted(df["Division"].unique())
)

#Margin Category Filter
margin = st.sidebar.multiselect(
    "Margin Category",
    options=sorted(df["Margin Category Risk Flag"].unique()),
    default=sorted(df["Margin Category Risk Flag"].unique())
)

#Product Filter
product = st.sidebar.multiselect(
    "Select Product",
    options=sorted(df["Product Name"].unique()),
    default=sorted(df["Product Name"].unique())
)

#Apply Filters
df = df[
    (df["Division"].isin(division)) &
    (df["Margin Category Risk Flag"].isin(margin)) &
    (df["Product Name"].isin(product))
] 


# Dashboard Title
st.markdown("""
# 🍬 Nassau Candy Sales Dashboard

### Executive Business Performance Dashboard

Analyze sales, profitability, cost structure and product concentration
to support data-driven business decisions.
""")

# Read Dataset
@st.cache_data
def load_data():
    return pd.read_csv("data/Nassau_Candy_Processed.csv")

df = load_data()


# Show Data
with st.expander("🔍 Exploratory Data Analysis"):
    st.subheader("Dataset Preview")
    st.dataframe(df.head())
    st.subheader("Dataset Information")
    st.write(f"Number of Rows: {df.shape[0]}")
    st.write(f"Number of Columns: {df.shape[1]}")
    st.subheader("Data Types")
    st.dataframe(df.dtypes.reset_index().rename(columns={"index": "Column", 0: "Data Type"}))
    st.subheader("Missing Values")
    missing_values = df.isnull().sum()
    st.dataframe(
    missing_values.reset_index().rename(
        columns={"index": "Column", 0: "Missing Values"}
    )
)   
    st.subheader("Duplicate Records")
    duplicates = df.duplicated().sum()
    st.write(f"Number of Duplicate Rows: {duplicates}")

    st.subheader("Summary Statistics")
    st.dataframe(df.describe())

#KPIs
st.subheader("📊 Business Performance Summary")

total_sales = df["Sales"].sum()
total_units = df["Units"].sum()
total_profit = df["Gross Profit"].sum()
total_cost = df["Cost"].sum()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="💰 Total Sales",
        value=f"${total_sales:,.2f}",
        help="Total revenue generated from all products."
    )

with col2:
    st.metric(
        label="💵 Gross Profit",
        value=f"${total_profit:,.2f}",
        help="Total profit earned after deducting product costs."
    )

with col3:
    st.metric(
        label="📦 Units Sold",
        value=f"{total_units:,}",
        help="Total quantity of products sold."
    )

with col4:
    st.metric(
        label="💸 Total Cost",
        value=f"${total_cost:,.2f}",
        help="Total production and procurement cost."
    )

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)
# ==========================================
# PRODUCT PROFITABILITY OVERVIEW
# ==========================================
st.header("📊 Product Profitability Overview")
st.caption("Analyze the products generating the highest profitability and their contribution to business performance.")

# Create Product Summary Table
product_summary = (
    df.groupby("Product Name")
    .agg({
        "Sales": "sum",
        "Gross Profit": "sum",
        "Gross Margin %": "mean",
        "Units": "sum"
    })
    .reset_index()
)
# Sort by Gross Margin %
product_summary = product_summary.sort_values(
    by="Gross Margin %",
    ascending=False
)
# Add Rank column
product_summary.insert(
    0,
    "Rank",
    range(1, len(product_summary) + 1)
)

# Create a copy for display
leaderboard = product_summary.copy()

# Format values
leaderboard["Sales"] = leaderboard["Sales"].map("${:,.2f}".format)
leaderboard["Gross Profit"] = leaderboard["Gross Profit"].map("${:,.2f}".format)
leaderboard["Gross Margin %"] = leaderboard["Gross Margin %"].map("{:.2f}%".format)
leaderboard["Units"] = leaderboard["Units"].map("{:,.0f}".format)

# Display the leaderboard
st.subheader("🏆 Top 10 Most Profitable Products")

st.dataframe(
    leaderboard.head(10),
    use_container_width=True,
    hide_index=True
)

st.info("""
#### 📌 Key Finding
The leaderboard identifies the products generating the strongest profitability through a combination of high sales and healthy gross margins.

---

#### 💼 Business Impact
These products contribute significantly to overall company profit and represent the most valuable part of the product portfolio.

---

#### ✅ Recommendation
Maintain strong inventory levels, prioritize these products in marketing campaigns, and monitor their performance regularly to sustain profitability.
""")

# ==========================================
# TOP 10 PRODUCTS BY GROSS PROFIT
# ==========================================

top_profit_products = (
    product_summary
    .sort_values(by="Gross Profit", ascending=False)
    .head(10)
)

fig = px.bar(
    top_profit_products,
    x="Gross Profit",
    y="Product Name",
    orientation="h",
    color="Gross Profit",
    title="Top 10 Products by Gross Profit",
    text="Gross Profit",

    hover_name="Product Name",
    hover_data={
        "Sales": ":$,.2f",
        "Units": ":,.0f",
        "Gross Margin %": ":.2f",
        "Gross Profit": ":$,.2f"
    }
)

fig.update_layout(

    xaxis_title="Gross Profit ($)",

    yaxis_title="Product",

    height=600

)

st.plotly_chart(
    fig,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
A small group of products generates a large share of the company's total gross profit.

---

#### 💼 Business Impact
These products have the greatest influence on overall financial performance and should be treated as strategic revenue drivers.

---

#### ✅ Recommendation
Focus promotional activities, inventory planning, and pricing strategies on these high-performing products while identifying opportunities to improve lower-performing products.
""")

# ==========================================
# PROFIT CONTRIBUTION ANALYSIS
# ==========================================

profit_contribution = (
    product_summary
    .sort_values(by="Gross Profit", ascending=False)
    .head(10)
)

fig = px.pie(
    profit_contribution,
    names="Product Name",
    values="Gross Profit",
    title="Profit Contribution by Top 10 Products",
    hole=0.5,

    hover_name="Product Name",

    hover_data={
        "Sales": ":$,.2f",
        "Units": ":,.0f",
        "Gross Margin %": ":.2f"
    }
)

fig.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

fig.update_layout(
    height=600,
    showlegend=True
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.info("""
#### 📌 Key Finding
The profit contribution is concentrated among a limited number of products rather than being evenly distributed across the portfolio.

---

#### 💼 Business Impact
Heavy dependence on a few products increases business risk if demand, pricing, or supply chain conditions change.

---

#### ✅ Recommendation
Expand the profitability of mid-performing products to reduce dependency on the current top profit contributors.
""")


st.divider()
st.markdown("<br>", unsafe_allow_html=True)
# ==========================================
# DIVISION PERFORMANCE DASHBOARD
# ==========================================

st.header("🏢 Division Performance Dashboard")
st.caption("Compare revenue, profitability, and margin performance across business divisions.")

division_summary = (
    df.groupby("Division")
    .agg({
        "Sales": "sum",
        "Gross Profit": "sum",
        "Gross Margin %": "mean",
        "Units": "sum"
    })
    .reset_index()
)

fig = px.bar(
    division_summary,
    x="Division",
    y=["Sales", "Gross Profit"],
    barmode="group",
    title="Revenue vs Gross Profit by Division",

    hover_data={
        "Gross Margin %": ":.2f",
        "Units": ":,.0f"
    }
)

fig.update_layout(

    xaxis_title="Division",

    yaxis_title="Amount ($)",

    height=500

)

st.plotly_chart(
    fig,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
Sales performance differs from profitability across divisions, showing that higher revenue does not always lead to higher profit.

---

#### 💼 Business Impact
Some divisions generate strong sales but lower returns because of higher operating or product costs.

---

#### ✅ Recommendation
Review pricing strategies and cost structures for lower-margin divisions while replicating successful practices from the most profitable divisions.
""")

# ==========================================
# AVERAGE GROSS MARGIN BY DIVISION
# ==========================================

margin_summary = division_summary.sort_values(
    by="Gross Margin %",
    ascending=False
)
fig = px.bar(
    margin_summary,
    x="Gross Margin %",
    y="Division",
    orientation="h",
    color="Gross Margin %",
    title="Average Gross Margin by Division",
    text="Gross Margin %",

    hover_name="Division",

    hover_data={
        "Sales": ":$,.2f",
        "Gross Profit": ":$,.2f",
        "Units": ":,.0f"
    }
)
fig.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)
fig.update_layout(
    xaxis_title="Average Gross Margin (%)",
    yaxis_title="Division",
    height=450,
    coloraxis_showscale=False
)
st.plotly_chart(
    fig,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
Gross margin varies across divisions, highlighting differences in pricing efficiency and cost management.

---

#### 💼 Business Impact
Higher-margin divisions retain more profit from every dollar of sales, improving overall business performance.

---

#### ✅ Recommendation
Analyze the pricing strategy and operational practices of high-margin divisions and apply successful approaches across other business units.
""")

# ==========================================
# DIVISION PERFORMANCE SUMMARY
# ==========================================

division_table = division_summary.sort_values(
    by="Gross Profit",
    ascending=False
).copy()

division_table.insert(
    0,
    "Rank",
    range(1, len(division_table) + 1)
)

division_table["Sales"] = division_table["Sales"].map("${:,.2f}".format)

division_table["Gross Profit"] = division_table["Gross Profit"].map("${:,.2f}".format)

division_table["Gross Margin %"] = division_table["Gross Margin %"].map("{:.2f}%".format)

division_table["Units"] = division_table["Units"].map("{:,.0f}".format)

st.subheader("📋 Division Performance Summary")

st.dataframe(
    division_table,
    use_container_width=True,
    hide_index=True
)
st.info("""
#### 📌 Key Finding
The summary provides a consolidated comparison of revenue, profit, margin, and sales volume for every business division.

---

#### 💼 Business Impact
Managers can quickly identify high-performing divisions as well as those requiring operational improvements.

---

#### ✅ Recommendation
Use this summary to support budgeting, investment planning, and strategic resource allocation.
""")

# ==========================================
# Overall Division Analysis
# ==========================================

st.subheader("📌 Executive Summary")

best_profit = division_summary.loc[
    division_summary["Gross Profit"].idxmax()
]

highest_margin = division_summary.loc[
    division_summary["Gross Margin %"].idxmax()
]

lowest_margin = division_summary.loc[
    division_summary["Gross Margin %"].idxmin()
]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🏆 Best Performing Division",
        best_profit["Division"],
        f"${best_profit['Gross Profit']:,.2f}"
    )

with col2:
    st.metric(
        "📈 Highest Margin Division",
        highest_margin["Division"],
        f"{highest_margin['Gross Margin %']:.2f}%"
    )

with col3:
    st.metric(
        "⚠️ Lowest Margin Division",
        lowest_margin["Division"],
        f"{lowest_margin['Gross Margin %']:.2f}%"
    )

st.warning("""
### 💡 Strategic Recommendation

• Continue investing in the highest-performing division to sustain revenue growth.

• Review pricing strategies and operating costs for the lowest-margin division to improve profitability.

• Replicate successful product and sales strategies from the highest-margin division across other divisions where appropriate.
""")

st.markdown("""
This summary highlights the strongest and weakest business divisions based on profitability and margin performance, helping management identify where to invest and where operational improvements are needed.
""")
st.divider()
st.markdown("<br>", unsafe_allow_html=True)
# ==========================================
# COST VS MARGIN DIAGNOSTICS
# ==========================================

st.header("📉 Cost vs Margin Diagnostics")
st.caption("Identify products with high production costs and evaluate profitability efficiency.")

fig = px.scatter(
    df,
    x="Cost",
    y="Gross Profit",
    color="Division",
    size="Sales",

    hover_name="Product Name",

    hover_data={
        "Division": True,
        "Sales": ":$,.2f",
        "Cost": ":$,.2f",
        "Gross Profit": ":$,.2f",
        "Gross Margin %": ":.2f",
        "Units": ":,.0f"
    },

    title="Cost vs Gross Profit by Product"
)
fig.update_layout(
    xaxis_title="Cost ($)",
    yaxis_title="Gross Profit ($)",
    height=600
)
st.plotly_chart(
    fig,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
Products with lower costs and higher profits represent the most operationally efficient part of the product portfolio.

---

#### 💼 Business Impact
Products with high costs but weak profits reduce overall profitability and may consume unnecessary business resources.

---

#### ✅ Recommendation
Review production costs, supplier contracts, and pricing strategies for products located in the high-cost, low-profit region.
""")

# ==========================================
# TOP 10 HIGHEST COST PRODUCTS
# ==========================================

cost_summary = (
    df.groupby("Product Name")
      .agg({
          "Cost": "sum",
          "Gross Profit": "sum",
          "Sales": "sum"
      })
      .reset_index()
)
top_cost_products = (
    cost_summary
    .sort_values(by="Cost", ascending=False)
    .head(10)
)
fig = px.bar(
    top_cost_products,
    x="Cost",
    y="Product Name",
    orientation="h",
    color="Cost",
    text="Cost",
    title="Top 10 Highest Cost Products",

    hover_name="Product Name",

    hover_data={
        "Sales": ":$,.2f",
        "Gross Profit": ":$,.2f",
        "Cost": ":$,.2f"
    }
)
fig.update_traces(
    texttemplate="$%{text:,.2f}",
    textposition="outside"
)

fig.update_layout(
    xaxis_title="Total Cost ($)",
    yaxis_title="Product",
    height=600,
    coloraxis_showscale=False
)
st.plotly_chart(
    fig,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
The highest-cost products account for a significant share of business expenditure.

---

#### 💼 Business Impact
High production costs reduce profitability unless supported by strong sales performance and healthy margins.

---

#### ✅ Recommendation
Monitor production efficiency, negotiate supplier pricing, and regularly evaluate product profitability to optimize costs.
""")

# ==========================================
# MARGIN RISK ANALYSIS
# ==========================================

normal_products = (df["Margin Category Risk Flag"] == "Normal").sum()
flagged_products = (df["Margin Category Risk Flag"] == "Flagged").sum()

total_products = len(df)

risk_rate = (flagged_products / total_products) * 100

st.subheader("🚩 Margin Risk Analysis")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "🟢 Normal Products",
        f"{normal_products:,}"
    )

with col2:
    st.metric(
        "🔴 Flagged Products",
        f"{flagged_products:,}"
    )

with col3:
    st.metric(
        "⚠️ Risk Rate",
        f"{risk_rate:.2f}%"
    )

margin_risk = (
    df["Margin Category Risk Flag"]
    .value_counts()
    .reset_index()
)

margin_risk.columns = [
    "Margin Category Risk Flag",
    "Number of Products"
]

fig = px.pie(
    margin_risk,
    names="Margin Category Risk Flag",
    values="Number of Products",
    hole=0.55,
    title="Product Risk Distribution",

    hover_data={
        "Number of Products": True
    }
)
fig.update_traces(
    textposition="inside",
    textinfo="percent+label"
)
fig.update_layout(
    height=550,
    legend_title="Risk Category"
)
st.plotly_chart(
    fig,
    use_container_width=True
)
flagged_products_table = (
    df[df["Margin Category Risk Flag"] == "Flagged"]
    [["Product Name", "Division", "Sales", "Cost", "Gross Profit", "Gross Margin %"]]
    .sort_values(by="Gross Margin %")
    .head(10)
)
flagged_products_table["Sales"] = flagged_products_table["Sales"].map("${:,.2f}".format)

flagged_products_table["Cost"] = flagged_products_table["Cost"].map("${:,.2f}".format)

flagged_products_table["Gross Profit"] = flagged_products_table["Gross Profit"].map("${:,.2f}".format)

flagged_products_table["Gross Margin %"] = flagged_products_table["Gross Margin %"].map("{:.2f}%".format)

st.subheader("🔍 Top 10 Flagged Products")

st.dataframe(
    flagged_products_table,
    hide_index=True,
    use_container_width=True
)
st.info("""
#### 📌 Key Finding
Most products maintain healthy margins, while a smaller group has been identified as low-margin risks.

---

#### 💼 Business Impact
Although the overall portfolio remains profitable, low-margin products reduce financial efficiency and may impact long-term profitability.

---

#### ✅ Recommendation
Prioritize flagged products for pricing reviews, supplier negotiations, or product redesign to improve margins.
""")

# ==========================================
# OVERALL COST & MARGIN ANALYSIS
# ==========================================

st.subheader("📌 Executive Summary")

highest_cost = (
    cost_summary.sort_values(by="Cost", ascending=False)
    .iloc[0]
)

highest_margin = (
    df.sort_values(by="Gross Margin %", ascending=False)
    .iloc[0]
)

attention_product = (
    df[df["Margin Category Risk Flag"] == "Flagged"]
    .sort_values(by="Gross Margin %")
    .iloc[0]
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 💰 Highest Cost Product")
    st.markdown(f"**{highest_cost['Product Name']}**")
    st.caption(f"Total Cost: ${highest_cost['Cost']:,.2f}")

with col2:
    st.markdown("### 📈 Highest Margin Product")
    st.markdown(f"**{highest_margin['Product Name']}**")
    st.caption(f"Gross Margin: {highest_margin['Gross Margin %']:.2f}%")

with col3:
    st.markdown("### 🚩 Needs Attention")
    st.markdown(f"**{attention_product['Product Name']}**")
    st.caption(f"Gross Margin: {attention_product['Gross Margin %']:.2f}%")

st.warning("""
### 💡 Strategic Recommendation

• Review the highest-cost products to ensure they generate sufficient profitability and justify their production costs.

• Preserve the pricing and operational strategies used by the highest-margin products as benchmarks for other product categories.

• Prioritize the flagged low-margin products for detailed cost analysis, supplier negotiations, or pricing adjustments to improve overall profitability.
""")

st.markdown("""
This summary highlights the products that drive the highest costs, deliver the strongest margins, and require immediate management attention. Together, these insights support data-driven decisions on pricing, cost optimization, and product portfolio management.
""")
st.divider()
st.markdown("<br>", unsafe_allow_html=True)
# ==========================================
# PROFIT CONCENTRATION ANALYSIS
# ==========================================

st.header("📈 Profit Concentration Analysis")
st.caption("Understand how total profit is distributed across the product portfolio using Pareto analysis.")

pareto = (
    df.groupby("Product Name")
      .agg({"Gross Profit": "sum"})
      .reset_index()
      .sort_values(by="Gross Profit", ascending=False)
)

pareto["Cumulative Profit"] = pareto["Gross Profit"].cumsum()

pareto["Cumulative %"] = (
    pareto["Cumulative Profit"]
    / pareto["Gross Profit"].sum()
) * 100

pareto_chart = pareto.head(20)

from plotly.subplots import make_subplots
import plotly.graph_objects as go

fig = make_subplots(specs=[[{"secondary_y": True}]])

fig.add_trace(

    go.Bar(
    x=pareto_chart["Product Name"],
    y=pareto_chart["Gross Profit"],
    name="Gross Profit",

    hovertemplate=
    "<b>%{x}</b><br>"
    "Gross Profit: $%{y:,.2f}"
    "<extra></extra>"
),

    secondary_y=False
)

fig.add_trace(

    go.Scatter(
    x=pareto_chart["Product Name"],
    y=pareto_chart["Cumulative %"],
    mode="lines+markers",
    name="Cumulative %",

    hovertemplate=
    "<b>%{x}</b><br>"
    "Cumulative Profit: %{y:.2f}%"
    "<extra></extra>"
),

    secondary_y=True
)

fig.update_layout(

    title="Pareto Analysis of Product Profit",

    height=600,

    xaxis_title="Products"

)

fig.update_yaxes(
    title_text="Gross Profit ($)",
    secondary_y=False
)

fig.update_yaxes(
    title_text="Cumulative Profit (%)",
    secondary_y=True,
    range=[0, 100]
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.info("""
#### 📌 Key Finding
A relatively small number of products contributes the majority of total gross profit, following the Pareto Principle.

---

#### 💼 Business Impact
The business depends heavily on its best-performing products to maintain overall profitability.

---

#### ✅ Recommendation
Protect these high-value products while expanding the profitability of the remaining product portfolio to reduce concentration risk.
""")

# ==========================================
# TOP 80% PROFIT CONTRIBUTING PRODUCTS
# ==========================================

top_profit_products = pareto[
    pareto["Cumulative %"] <= 80
].copy()

top_profit_products["Profit Contribution %"] = (
    top_profit_products["Gross Profit"]
    / pareto["Gross Profit"].sum()
) * 100

display_table = top_profit_products.copy()

display_table["Gross Profit"] = display_table["Gross Profit"].map("${:,.2f}".format)

display_table["Profit Contribution %"] = display_table[
    "Profit Contribution %"
].map("{:.2f}%".format)

st.subheader("🏆 Products Driving 80% of Total Profit")

st.dataframe(
    display_table[
        [
            "Product Name",
            "Gross Profit",
            "Profit Contribution %",
            "Cumulative %"
        ]
    ],
    hide_index=True,
    use_container_width=True
)

st.info("""
#### 📌 Key Finding
Only a limited number of products generate approximately 80% of the company's total gross profit.

---

#### 💼 Business Impact
These products are the core drivers of business success and require continuous monitoring.

---

#### ✅ Recommendation
Ensure consistent product availability, customer retention, and targeted marketing for these high-value products.
""")

# ==========================================
# PROFIT CONCENTRATION KPIs
# ==========================================

top_product = pareto.iloc[0]

top_profit_count = len(top_profit_products)

total_products = len(pareto)

top_product_percentage = (
    top_profit_count / total_products
) * 100

st.subheader("📈 Profit Concentration Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🏆 Top Profit Product")
    st.markdown(f"**{top_product['Product Name']}**")
    st.caption(f"Gross Profit: ${top_product['Gross Profit']:,.2f}")

with col2:
    st.markdown("### 📦 Products Driving 80% Profit")
    st.markdown(f"**{top_profit_count} Products**")
    st.caption(f"Out of {total_products} Total Products")

with col3:
    st.markdown("### 📊 Profit Concentration")
    st.markdown(f"**{top_product_percentage:.1f}%**")
    st.caption("of Products Generate ~80% Profit")

st.info("""
#### 📌 Key Finding
Profitability is concentrated among a relatively small percentage of products.

---

#### 💼 Business Impact
A concentrated profit structure increases business exposure if demand for key products declines.

---

#### ✅ Recommendation
Develop growth strategies for mid-performing products to build a more balanced and resilient product portfolio.
""")

# ==========================================
# EXECUTIVE SUMMARY
# ==========================================

st.subheader("📌 Executive Summary")

top_product = pareto.iloc[0]

top_profit_count = len(top_profit_products)

total_products = len(pareto)

profit_concentration = (
    top_profit_count / total_products
) * 100

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🏆 Highest Profit Product")
    st.markdown(f"**{top_product['Product Name']}**")
    st.caption(f"Gross Profit: ${top_product['Gross Profit']:,.2f}")

with col2:
    st.markdown("### 📦 Core Profit Drivers")
    st.markdown(f"**{top_profit_count} Products**")
    st.caption("Generate ~80% of Total Profit")

with col3:
    st.markdown("### 📊 Product Concentration")
    st.markdown(f"**{profit_concentration:.1f}%**")
    st.caption("of Products Drive ~80% Profit")

st.warning("""
### 💡 Strategic Recommendation

• Prioritize the high-profit products by ensuring consistent inventory availability and targeted marketing campaigns.

• Protect these key products through competitive pricing, supplier reliability, and strong customer retention initiatives.

• Diversify the product portfolio by improving the profitability of lower-performing products to reduce dependence on a small number of high-profit items.
""")

st.markdown("""
This analysis reveals that a relatively small group of products contributes the majority of the company's gross profit, consistent with the Pareto Principle. Protecting these high-performing products while improving the profitability of the remaining portfolio can strengthen long-term business performance and reduce operational risk.
""")

st.divider()
st.markdown("<br>", unsafe_allow_html=True)
st.header("📌 Key Business Recommendations")
# Best Performing Division
best_division = division_summary.loc[
    division_summary["Gross Profit"].idxmax()
]

# Highest Profit Product
best_product = pareto.iloc[0]

# Number of Flagged Products
flagged_count = (df["Margin Category Risk Flag"] == "Flagged").sum()

# Products Driving 80% Profit
profit_driver_count = len(top_profit_products)

# Total Products
total_products = len(pareto)

profit_percentage = (profit_driver_count / total_products) * 100
col1, col2 = st.columns(2)

with col1:

    st.success(f"""
### 🏆 Business Strengths

✅ Highest Profit Product: **{best_product['Product Name']}**

✅ Best Performing Division: **{best_division['Division']}**

✅ Strong Revenue generated from a focused set of high-value products.

✅ Most products maintain healthy profit margins.
""")

with col2:

    st.warning(f"""
### ⚠ Opportunities for Improvement

• **{flagged_count}** products require margin improvement.

• Only **{profit_percentage:.1f}%** of products generate nearly **80%** of total profit.

• High-cost products should be reviewed for cost optimization.

• Diversify profitability across more products to reduce business risk.
""")

st.info("""
## 💡 Final Business Recommendation

Based on the overall analysis, Nassau Candy has a strong portfolio of profitable products and well-performing business divisions. However, profitability is concentrated among a relatively small number of products, increasing dependency on key revenue drivers.

To improve long-term business performance, the company should:

• Continue investing in its highest-performing products and divisions.

• Optimize pricing and production costs for low-margin products.

• Expand the profitability of mid-performing products to reduce concentration risk.

• Use data-driven decision making for inventory planning, marketing investments, and product portfolio management.

These actions will help improve profitability, operational efficiency, and long-term business sustainability.
""")

st.divider()

st.caption(
    "Developed by Shikha Singh | Nassau Candy Business Performance Dashboard | Streamlit • Python • Plotly"
)
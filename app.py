
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Financial Intelligence",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "products.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE)

    data["Profit_Contribution"] = (
        data["Potential_Profit"] /
        data["Potential_Profit"].sum() * 100
    ).round(2)

    return data

df = load_data()

st.sidebar.title("Dashboard Filters")

categories = ["All"] + sorted(df["Category"].unique().tolist())

selected_category = st.sidebar.selectbox(
    "Select Category",
    categories
)

filtered = (
    df.copy() if selected_category == "All"
    else df[df["Category"] == selected_category].copy()
)

if filtered.empty:
    st.warning("No products found.")
    st.stop()

total_revenue = filtered["Potential_Revenue"].sum()
total_cost = filtered["Stock_Cost"].sum()
total_profit = filtered["Potential_Profit"].sum()

gross_margin = (
    total_profit / total_revenue * 100
    if total_revenue else 0
)

st.title("Financial Intelligence Dashboard")
st.caption("Inventory Profitability & Business Intelligence")

st.info(
    "These are potential inventory values, assuming all stock "
    "is sold at the listed prices."
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Potential Revenue", f"{total_revenue:,.0f} EGP")
c2.metric("Inventory Cost", f"{total_cost:,.0f} EGP")
c3.metric("Potential Gross Profit", f"{total_profit:,.0f} EGP")
c4.metric("Gross Margin", f"{gross_margin:.2f}%")

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Potential Profit by Product")

    fig = px.bar(
        filtered.sort_values("Potential_Profit", ascending=False),
        x="Product",
        y="Potential_Profit",
        color="Category"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Profit Margin by Product")

    fig = px.bar(
        filtered.sort_values("Profit_Margin", ascending=False),
        x="Product",
        y="Profit_Margin",
        color="Category"
    )

    st.plotly_chart(fig, use_container_width=True)

st.subheader("Profit Contribution")

fig = px.pie(
    filtered,
    names="Product",
    values="Potential_Profit",
    hole=0.4
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("Product Financial Details")

columns = [
    "Product", "Category", "Selling_Price",
    "Unit_Cost", "Stock", "Unit_Profit",
    "Profit_Margin", "Profit_Contribution",
    "Potential_Revenue", "Stock_Cost",
    "Potential_Profit"
]

st.dataframe(
    filtered[columns],
    use_container_width=True,
    hide_index=True
)

st.subheader("Business Recommendations")

for _, row in filtered.iterrows():

    if row["Profit_Margin"] < 25:
        st.warning(
            f'{row["Product"]}: Review pricing and costs. '
            f'Margin = {row["Profit_Margin"]:.2f}%'
        )

    elif row["Profit_Contribution"] >= 15:
        st.success(
            f'{row["Product"]}: Important profit contributor. '
            'Monitor stock and demand.'
        )

    elif row["Profit_Margin"] >= 50:
        st.info(
            f'{row["Product"]}: High margin. '
            'Evaluate marketing expansion.'
        )

    else:
        st.write(
            f'{row["Product"]}: Maintain current strategy '
            'and monitor sales.'
        )

csv_data = filtered.to_csv(index=False).encode("utf-8-sig")

st.download_button(
    "Download Financial Report",
    data=csv_data,
    file_name="financial_report.csv",
    mime="text/csv"
)


import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Retail Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# 2. LOAD DATASET
# --------------------------------

@st.cache_data
def load_data():
    data = pd.read_csv("final_retail_sales.csv")

    data["Date"] = pd.to_datetime(data["Date"])

    if "Month" not in data.columns:
        data["Month"] = data["Date"].dt.month_name()

    if "Age Group" not in data.columns:
        data["Age Group"] = pd.cut(
            data["Age"],
            bins=[17, 25, 35, 45, 55, 65],
            labels=["18-25", "26-35", "36-45", "46-55", "56-64"]
        )

    return data


df = load_data()

# --------------------------------
# 3. DASHBOARD TITLE
# --------------------------------

st.title("📊 Retail Sales Dashboard")

st.markdown(
    "Explore retail sales performance, "
    "customer patterns, and product trends."
)

st.divider()

# --------------------------------
# 4. SIDEBAR FILTERS
# --------------------------------

st.sidebar.header("Dashboard Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_gender = st.sidebar.multiselect(
    "Select Gender",
    options=sorted(df["Gender"].dropna().unique()),
    default=sorted(df["Gender"].dropna().unique())
)

selected_category = st.sidebar.multiselect(
    "Select Product Category",
    options=sorted(df["Product Category"].dropna().unique()),
    default=sorted(df["Product Category"].dropna().unique())
)

# --------------------------------
# 5. APPLY FILTERS
# --------------------------------

filtered_df = df.copy()

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]

filtered_df = filtered_df[
    filtered_df["Gender"].isin(selected_gender) &
    filtered_df["Product Category"].isin(selected_category)
]

# --------------------------------
# 6. KEY PERFORMANCE INDICATORS
# --------------------------------

st.subheader("Key Performance Indicators")

total_revenue = filtered_df["Total Amount"].sum()
total_transactions = filtered_df["Transaction ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()

average_order_value = (
    total_revenue / total_transactions
    if total_transactions > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"{total_revenue:,.0f}")
col2.metric("Transactions", f"{total_transactions:,}")
col3.metric("Items Sold", f"{total_quantity:,}")
col4.metric("Average Transaction", f"{average_order_value:,.2f}")

st.divider()

# --------------------------------
# 7. REVENUE BY PRODUCT CATEGORY
# --------------------------------

st.subheader("Revenue by Product Category")

category_sales = (
    filtered_df.groupby("Product Category")["Total Amount"]
    .sum()
    .reset_index()
)

fig_category = px.bar(
    category_sales,
    x="Product Category",
    y="Total Amount",
    color="Product Category",
    text_auto=True,
    title="Revenue by Product Category"
)

st.plotly_chart(fig_category, use_container_width=True)

# --------------------------------
# 8. MONTHLY REVENUE ANALYSIS
# --------------------------------

st.subheader("Monthly Revenue Trend")

monthly_sales = (
    filtered_df.groupby(
        filtered_df["Date"].dt.to_period("M").astype(str)
    )["Total Amount"]
    .sum()
    .reset_index()
)

monthly_sales.columns = ["Month", "Revenue"]

fig_monthly = px.line(
    monthly_sales,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend"
)

st.plotly_chart(fig_monthly, use_container_width=True)

# --------------------------------
# 9. REVENUE BY AGE GROUP
# --------------------------------

st.subheader("Revenue by Age Group")

age_sales = (
    filtered_df.groupby("Age Group", observed=False)["Total Amount"]
    .sum()
    .reset_index()
)

fig_age = px.bar(
    age_sales,
    x="Age Group",
    y="Total Amount",
    color="Age Group",
    text_auto=True,
    title="Revenue by Customer Age Group"
)

st.plotly_chart(fig_age, use_container_width=True)

# --------------------------------
# 10. GENDER-BASED SALES ANALYSIS
# --------------------------------

st.subheader("Revenue by Gender")

gender_sales = (
    filtered_df.groupby("Gender")["Total Amount"]
    .sum()
    .reset_index()
)

fig_gender = px.pie(
    gender_sales,
    names="Gender",
    values="Total Amount",
    title="Revenue Distribution by Gender",
    hole=0.4
)

st.plotly_chart(fig_gender, use_container_width=True)

# --------------------------------
# 11. QUANTITY SOLD BY CATEGORY
# --------------------------------

st.subheader("Quantity Sold by Product Category")

category_quantity = (
    filtered_df.groupby("Product Category")["Quantity"]
    .sum()
    .reset_index()
)

fig_quantity = px.bar(
    category_quantity,
    x="Product Category",
    y="Quantity",
    color="Product Category",
    text_auto=True,
    title="Quantity Sold by Product Category"
)

st.plotly_chart(fig_quantity, use_container_width=True)

# --------------------------------
# 12. FILTERED DATA TABLE
# --------------------------------

st.subheader("Filtered Sales Data")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# --------------------------------
# 13. DOWNLOAD FILTERED DATA
# --------------------------------

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Dataset",
    data=csv_data,
    file_name="filtered_retail_sales.csv",
    mime="text/csv"
)

# --------------------------------
# 14. FOOTER
# --------------------------------

st.divider()

st.caption(
    "Retail Sales Analysis Dashboard | "
    "Built with Python, Pandas, Plotly and Streamlit"
)

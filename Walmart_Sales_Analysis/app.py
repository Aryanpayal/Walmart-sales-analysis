import streamlit as st
import pandas as pd
import plotly.express as px
from src.etl import clean_sales_data
from src.database import save_dataframe, read_sales
from src.analytics import kpis, group_sales, monthly_sales
from src.simulator import simulate

st.set_page_config(page_title="Walmart Sales Analysis", page_icon="📊", layout="wide")
st.title("🛒 Walmart Sales Analysis")
st.caption("End-to-End Data Pipeline | Interactive Analytics | What-If Business Simulator")

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload Walmart sales CSV", type=["csv"])
    st.caption("If no file is uploaded, the app loads the included sample dataset.")
    if st.button("Load / Process Dataset", use_container_width=True):
        try:
            raw = pd.read_csv(uploaded) if uploaded else pd.read_csv("data/walmart_sales_sample.csv")
            cleaned = clean_sales_data(raw)
            rows = save_dataframe(cleaned)
            st.session_state["sales_df"] = cleaned
            st.session_state["loaded"] = True
            st.success(f"Processed and saved {rows:,} records.")
        except Exception as e:
            st.error(str(e))

if "sales_df" not in st.session_state:
    try:
        raw = pd.read_csv("data/walmart_sales_sample.csv")
        st.session_state["sales_df"] = clean_sales_data(raw)
        st.session_state["loaded"] = False
    except Exception as e:
        st.error(f"Could not load sample data: {e}")
        st.stop()

df = st.session_state["sales_df"].copy()
if df.empty:
    st.warning("No valid sales records found.")
    st.stop()

st.sidebar.divider()
st.sidebar.subheader("Dashboard Filters")
branches = st.sidebar.multiselect("Branch", sorted(df["branch"].astype(str).unique()), default=sorted(df["branch"].astype(str).unique()))
categories = st.sidebar.multiselect("Product category", sorted(df["product_line"].astype(str).unique()), default=sorted(df["product_line"].astype(str).unique()))
customers = st.sidebar.multiselect("Customer type", sorted(df["customer_type"].astype(str).unique()), default=sorted(df["customer_type"].astype(str).unique()))
filtered = df[df["branch"].astype(str).isin(branches) & df["product_line"].astype(str).isin(categories) & df["customer_type"].astype(str).isin(customers)]
if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🔎 Business Analysis", "🧪 What-If Simulator", "🗃️ Data Explorer"])
m = kpis(filtered)
with tab1:
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Total Revenue", f"${m['revenue']:,.2f}")
    c2.metric("Gross Profit", f"${m['profit']:,.2f}")
    c3.metric("Transactions", f"{m['orders']:,}")
    c4.metric("Units Sold", f"{m['units']:,}")
    c5.metric("Profit Margin", f"{m['margin']:.1f}%")
    left,right = st.columns(2)
    monthly = monthly_sales(filtered)
    with left:
        st.subheader("Monthly Revenue")
        st.plotly_chart(px.line(monthly, x="month", y="revenue", markers=True), use_container_width=True)
    with right:
        st.subheader("Revenue by Product Category")
        cat = group_sales(filtered, "product_line")
        st.plotly_chart(px.bar(cat, x="product_line", y="revenue", color="product_line"), use_container_width=True)
    left,right = st.columns(2)
    with left:
        st.subheader("Branch Performance")
        branch = group_sales(filtered, "branch")
        st.plotly_chart(px.bar(branch, x="branch", y="revenue", color="branch"), use_container_width=True)
    with right:
        st.subheader("Sales by Time of Day")
        tod = group_sales(filtered, "time_of_day")
        st.plotly_chart(px.pie(tod, names="time_of_day", values="revenue", hole=.45), use_container_width=True)

with tab2:
    st.subheader("Business performance breakdown")
    dimension = st.selectbox("Analyse by", ["branch","city","product_line","payment","customer_type","gender","day_name"])
    result = group_sales(filtered, dimension)
    st.dataframe(result, use_container_width=True, hide_index=True)
    st.subheader("Revenue vs Profit")
    st.plotly_chart(px.scatter(result, x="revenue", y="profit", size="units", color=dimension,
                               hover_name=dimension), use_container_width=True)
    st.subheader("Key observations")
    best = result.iloc[0]
    st.write(f"Highest revenue in the selected breakdown: **{best[dimension]}** "
             f"with revenue of **${best['revenue']:,.2f}**.")
    st.write(f"Overall selected-data average order value: **${m['avg_order']:,.2f}**.")

with tab3:
    st.subheader("What-If Business Simulator")
    st.write("Change business assumptions to estimate how revenue, costs and profit could respond. "
             "This is a scenario model, not a guaranteed forecast.")
    base_rev = float(filtered["total"].sum())
    base_cost = float(filtered["cogs"].sum())
    a,b = st.columns(2)
    with a:
        price = st.slider("Selling price change (%)", -30, 30, 0)
        demand = st.slider("Demand / quantity change (%)", -50, 100, 0)
    with b:
        discount = st.slider("Discount applied (%)", 0, 50, 0)
        cost = st.slider("Unit cost change (%)", -30, 50, 0)
    scenario = simulate(base_rev, base_cost, price, demand, discount, cost)
    x1,x2,x3 = st.columns(3)
    x1.metric("Estimated Revenue", f"${scenario['revenue']:,.2f}", f"{scenario['revenue']-base_rev:,.2f}")
    x2.metric("Estimated Profit", f"${scenario['profit']:,.2f}", f"{scenario['profit_change']:,.2f}")
    x3.metric("Profit change", f"{scenario['profit_change_pct']:.1f}%")
    compare = pd.DataFrame({"Metric":["Revenue","Profit"],"Baseline":[base_rev,m["profit"]],
                            "Scenario":[scenario["revenue"],scenario["profit"]]})
    st.plotly_chart(px.bar(compare, x="Metric", y=["Baseline","Scenario"], barmode="group",
                           title="Baseline vs Scenario"), use_container_width=True)
    st.info("Assumption: demand change is entered independently. Price and discount changes affect realized revenue; "
            "cost change affects cost per unit. For a research-grade model, estimate demand elasticity from historical data.")

with tab4:
    st.subheader("Processed sales records")
    st.write(f"Showing {len(filtered):,} records after filters.")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Download filtered data as CSV", filtered.to_csv(index=False).encode("utf-8"),
                       "walmart_filtered_sales.csv", "text/csv")
    st.subheader("Data quality summary")
    st.write({"rows":len(filtered), "duplicate_rows":int(filtered.duplicated().sum()),
              "missing_values":int(filtered.isna().sum().sum())})

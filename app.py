import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Online Retail Executive Dashboard", page_icon="📊", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv("data/online_retail_clean.csv.gz", parse_dates=["InvoiceDate"],
                       dtype={"InvoiceNo": str, "StockCode": str})


@st.cache_data
def to_csv(frame):
    return frame.to_csv(index=False).encode("utf-8-sig")


def kpis(d):
    sales = d[d.Quantity > 0]
    gross = sales.Revenue.sum()
    returned = -d[d.Quantity < 0].Revenue.sum()
    orders = sales.InvoiceNo.nunique()
    return {"Net revenue": d.Revenue.sum(), "Orders": orders,
            "Average order value": gross / orders if orders else 0,
            "Registered customers": sales.CustomerID.nunique(),
            "Cancellation rate": returned / gross * 100 if gross else 0}


df = load_data()
first, last = df.InvoiceDate.min().date(), df.InvoiceDate.max().date()

st.sidebar.header("Filters")
dates = st.sidebar.date_input("Date range", (first, last), min_value=first, max_value=last)
countries = st.sidebar.multiselect("Country", sorted(df.Country.unique()), placeholder="All countries")
types = st.sidebar.multiselect("Customer type", ["Registered", "Guest"], default=["Registered", "Guest"])

if len(dates) != 2:
    st.info("Pick an end date to continue.")
    st.stop()
start, end = pd.Timestamp(dates[0]), pd.Timestamp(dates[1]) + pd.Timedelta(days=1)

base = df[df.CustomerType.isin(types)]
if countries:
    base = base[base.Country.isin(countries)]
data = base[(base.InvoiceDate >= start) & (base.InvoiceDate < end)]

st.title("Online Retail Executive Dashboard")
if not (data.Quantity > 0).any():
    st.warning("No sales match these filters. Widen the date range or add a country or customer type.")
    st.stop()

# deltas: previous period of equal length, only when the data fully covers it
prev_start = start - (end - start)
prev = base[(base.InvoiceDate >= prev_start) & (base.InvoiceDate < start)]
before = kpis(prev) if prev_start.date() >= first and len(prev) else None
now = kpis(data)
for col, (name, value) in zip(st.columns(5), now.items()):
    money = name in ("Net revenue", "Average order value")
    text = f"{value:.1f}%" if name == "Cancellation rate" else f"{'£' if money else ''}{value:,.0f}"
    delta = None
    if before and before[name] > 0:
        if name == "Cancellation rate":
            delta = f"{value - before[name]:+.1f} pts"
        else:
            delta = f"{(value / before[name] - 1) * 100:+.1f}%"
    col.metric(name, text, delta, delta_color="inverse" if name == "Cancellation rate" else "normal")
st.caption("Deltas compare with the preceding period of the same length, when the data covers it.")

by_country = data.groupby("Country").Revenue.sum().sort_values(ascending=False)
products = (data.groupby("StockCode").agg(Product=("Description", "first"), Units=("Quantity", "sum"),
            Revenue=("Revenue", "sum")).query("Units > 0 and Revenue > 0"))
if now["Net revenue"] > 0 and len(products):
    top = products.Revenue.idxmax()
    st.info(f"**Insight:** {by_country.index[0]} brings {by_country.iloc[0] / now['Net revenue']:.0%} "
            f"of net revenue. The top product is {products.Product[top].title()} (£{products.Revenue[top]:,.0f}).")
if now["Cancellation rate"] > 5:
    st.warning(f"Cancellations equal {now['Cancellation rate']:.1f}% of gross sales. Review large cancelled orders.")

monthly = data.groupby(data.InvoiceDate.dt.to_period("M")).agg(Revenue=("Revenue", "sum"))
monthly["Orders"] = data[data.Quantity > 0].groupby(data.InvoiceDate.dt.to_period("M")).InvoiceNo.nunique()
months = monthly.index.astype(str)
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Bar(x=months, y=monthly.Revenue, name="Net revenue (£)"))
fig.add_trace(go.Scatter(x=months, y=monthly.Orders, name="Orders", mode="lines+markers"), secondary_y=True)
fig.update_layout(title="Monthly trend", hovermode="x unified", legend=dict(orientation="h", y=-0.2))
fig.update_xaxes(type="category")
st.plotly_chart(fig)
st.caption("December 2011 is a partial month (data ends on 9 December).")

left, right = st.columns(2)
best = products.nlargest(10, "Revenue").sort_values("Revenue")
left.plotly_chart(px.bar(best, x="Revenue", y="Product", orientation="h", title="Top 10 products (£)"))
points = products.assign(Price=products.Revenue / products.Units).nlargest(300, "Revenue")
right.plotly_chart(px.scatter(points, x="Price", y="Units", size="Revenue", hover_name="Product",
                              log_x=True, log_y=True, trendline="ols" if len(points) > 2 else None,
                              trendline_options=dict(log_x=True, log_y=True),
                              title="Average price vs. units (top 300)"))

st.subheader("Country drill-down")
st.dataframe(by_country.round(0).rename("Net revenue (£)"))
if st.checkbox("Prepare filtered CSV"):
    st.download_button("Download filtered CSV", to_csv(data), "filtered_sales.csv", "text/csv")

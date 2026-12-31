import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts
import filters

st.set_page_config(page_title="Data Dashboard", layout="wide")


@st.cache_data
def load(path):
    return filters.clean(pd.read_csv(path))


path = filters.find_csv()
if path is None:
    st.error("No CSV found. Put your dataset inside the data folder.")
    st.stop()
df = load(path)
dates, nums, cats = filters.column_types(df)


def pick(preferred, options):
    return preferred if preferred in options else options[0]


hotel = "hotel" in df
st.title("Hotel booking demand dashboard" if hotel else "Data dashboard")
st.write("Explore bookings, prices and cancellations. Use the sidebar to filter every chart at once."
         if hotel else "Use the sidebar to filter every chart at once.")

# ---------- filters ----------
if "v" not in st.session_state:
    st.session_state.v = 0
v = st.session_state.v  # changing v recreates the widgets, which resets them
args = {}
with st.sidebar:
    st.header("Filters")
    if st.button("Reset filters"):
        st.session_state.v += 1
        st.rerun()
    if dates:
        d = dates[0]
        lo, hi = df[d].min().date(), df[d].max().date()
        args.update(date_col=d, dates=st.date_input("Date range", (lo, hi), lo, hi, key=f"d{v}"))
    small = [c for c in cats if df[c].nunique() <= 300] or cats
    cat_col = pick("hotel", small)
    args.update(cat_col=cat_col, cats=st.multiselect(
        charts.nice(cat_col), sorted(df[cat_col].astype(str).unique()), key=f"c{v}"))
    num_col = st.selectbox("Number column", nums, index=nums.index(pick("lead_time", nums)), key=f"nc{v}")
    lo, hi = float(df[num_col].min()), float(df[num_col].max())
    if lo < hi:
        args.update(num_col=num_col, num_range=st.slider("Value range", lo, hi, (lo, hi), key=f"n{v}{num_col}"))
    multi_col = st.selectbox("Multi-select column", small, index=small.index(pick("country", small)), key=f"mc{v}")
    args.update(multi_col=multi_col, multi=st.multiselect(
        "Values", sorted(df[multi_col].astype(str).unique()), key=f"m{v}{multi_col}"))
    args["search"] = st.text_input("Search text", key=f"s{v}")

data = filters.apply_filters(df, **args)
if data.empty:
    st.warning("No records match. Change or reset the filters.")
    st.stop()

# ---------- KPI cards ----------
price = pick("adr", nums)
k = st.columns(5)
k[0].metric("Total records", f"{len(data):,}")
k[1].metric(f"Average {charts.nice(price)}", f"{data[price].mean():,.1f}")
k[2].metric(f"Highest {charts.nice(price)}", f"{data[price].max():,.1f}")
k[3].metric(f"Lowest {charts.nice(price)}", f"{data[price].min():,.1f}")
if "is_canceled" in data:
    k[4].metric("Cancellation rate", f"{data['is_canceled'].mean():.1%}")

# ---------- charts ----------
cat = pick("market_segment", small)
x = pick("lead_time", nums)
date = dates[0] if dates else None


def show(where, fig):
    where.pyplot(fig)
    plt.close(fig)


st.header("Who is booking")
a, b = st.columns(2)
show(a, charts.pie(data, cat))
show(b, charts.count(data, pick("customer_type", small)))

st.header("Trends over time")
if date:
    a, b = st.columns(2)
    show(a, charts.line(data, date, price))
    show(b, charts.area(data, date))
else:
    st.info("This dataset has no date column.")

st.header("Prices and behaviour")
a, b = st.columns(2)
show(a, charts.histogram(data, price))
show(b, charts.bar(data, cat, price))
a, b = st.columns(2)
show(a, charts.scatter(data, x, price))
show(b, charts.box(data, pick("hotel", small), price))
a, b = st.columns(2)
show(a, charts.violin(data, pick("hotel", small), x))

st.header("How the numbers relate")
show(st, charts.heatmap(data, nums))

with st.expander("See the filtered data"):
    st.dataframe(data.head(500))

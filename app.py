import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Geospatial Data Analysis",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ Geospatial Data Analysis")
st.write(
    "Analyze location-based sales data to identify "
    "optimal areas for business expansion."
)

# SAMPLE LOCATION DATA
@st.cache_data
def load_sample_data():

    data = {
        "city": [
            "Bengaluru", "Mysuru", "Mangaluru",
            "Hubballi", "Belagavi", "Shivamogga",
            "Tumakuru", "Hassan", "Udupi",
            "Kalaburagi", "Ballari", "Raichur",
            "Kolar", "Davangere", "Chikkamagaluru"
        ],

        "latitude": [
            12.9716, 12.2958, 12.9141,
            15.3647, 15.8497, 13.9299,
            13.3379, 13.0033, 13.3409,
            17.3297, 15.1394, 16.2076,
            13.1367, 14.4644, 13.3161
        ],

        "longitude": [
            77.5946, 76.6394, 74.8560,
            75.1240, 74.4977, 75.5681,
            77.1173, 76.1004, 74.7421,
            76.8343, 76.9214, 77.3463,
            78.1292, 75.9218, 75.7720
        ],

        "sales": [
            920000, 510000, 470000,
            390000, 310000, 280000,
            350000, 220000, 330000,
            240000, 290000, 180000,
            270000, 260000, 210000
        ],

        "demand": [
            980, 620, 590, 530, 480,
            420, 510, 360, 450, 430,
            470, 340, 440, 400, 350
        ],

        "store_count": [
            12, 5, 4, 3, 2, 2, 3, 1,
            2, 1, 2, 1, 2, 2, 1
        ]
    }

    return pd.DataFrame(data)


# DATA UPLOAD
st.sidebar.header("Upload Location Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.sidebar.success("Dataset uploaded successfully!")
else:
    df = load_sample_data()
    st.sidebar.info("Using sample Karnataka location data.")


# DATA VALIDATION
required_columns = [
    "city",
    "latitude",
    "longitude",
    "sales",
    "demand",
    "store_count"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error("Missing columns: " + ", ".join(missing))
    st.stop()

for col in [
    "latitude", "longitude",
    "sales", "demand", "store_count"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required_columns)

df = df[
    df["latitude"].between(-90, 90)
    & df["longitude"].between(-180, 180)
    & (df["sales"] >= 0)
    & (df["demand"] >= 0)
    & (df["store_count"] >= 0)
]

if df.empty:
    st.warning("No valid location data found.")
    st.stop()


# SIDEBAR FILTER
st.sidebar.header("Location Filter")

cities = sorted(df["city"].astype(str).unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

df = df[df["city"].astype(str).isin(selected_cities)]

if df.empty:
    st.warning("Please select at least one city.")
    st.stop()


# CALCULATE EXPANSION OPPORTUNITIES
demand_median = df["demand"].median()
store_median = df["store_count"].median()

df["expansion_opportunity"] = (
    (df["demand"] >= demand_median)
    & (df["store_count"] <= store_median)
)

df["demand_per_store"] = np.where(
    df["store_count"] > 0,
    df["demand"] / df["store_count"],
    df["demand"]
)


# KEY METRICS
st.subheader("Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Locations",
    len(df)
)

c2.metric(
    "Total Sales",
    f"₹{df['sales'].sum():,.0f}"
)

c3.metric(
    "Total Customer Demand",
    f"{df['demand'].sum():,.0f}"
)

c4.metric(
    "Expansion Opportunities",
    int(df["expansion_opportunity"].sum())
)

st.divider()


# GEOGRAPHICAL MAP
st.subheader("📍 Geographical Sales Distribution")

st.write(
    "The map displays the geographical locations "
    "included in the selected dataset."
)

map_data = df.rename(
    columns={
        "latitude": "lat",
        "longitude": "lon"
    }
)

st.map(
    map_data[["lat", "lon"]],
    zoom=5,
    use_container_width=True
)


# SALES BY CITY
st.subheader("📊 Sales by Location")

sales_data = df.sort_values(
    "sales",
    ascending=True
)

fig1 = px.bar(
    sales_data,
    x="sales",
    y="city",
    orientation="h",
    color="sales",
    title="Total Sales by City",
    labels={
        "sales": "Sales (₹)",
        "city": "City"
    }
)

st.plotly_chart(
    fig1,
    use_container_width=True
)


# CUSTOMER DEMAND ANALYSIS
st.subheader("📈 Customer Demand Analysis")

fig2 = px.bar(
    df.sort_values("demand", ascending=False),
    x="city",
    y="demand",
    color="demand",
    title="Customer Demand by City"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)


# DEMAND VS EXISTING STORES
st.subheader("🏬 Demand vs Business Presence")

fig3 = px.scatter(
    df,
    x="store_count",
    y="demand",
    size="sales",
    color="expansion_opportunity",
    hover_name="city",
    title="Identify High Demand and Low Presence Areas",
    labels={
        "store_count": "Existing Stores",
        "demand": "Customer Demand",
        "expansion_opportunity": "Expansion Opportunity"
    }
)

st.plotly_chart(
    fig3,
    use_container_width=True
)


# EXPANSION ANALYSIS
st.subheader("💡 Potential Business Expansion Areas")

opportunities = df[
    df["expansion_opportunity"]
].sort_values(
    "demand_per_store",
    ascending=False
)

if not opportunities.empty:

    st.dataframe(
        opportunities[
            [
                "city",
                "sales",
                "demand",
                "store_count",
                "demand_per_store"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    best_city = opportunities.iloc[0]["city"]

    st.success(
        f"{best_city} is a potential expansion area "
        "based on the demand and existing store comparison."
    )

else:

    st.info(
        "No expansion opportunities found "
        "under the current selection."
    )


# COMPLETE DATASET
st.subheader("Location Data")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)


# DOWNLOAD RESULTS
st.download_button(
    label="Download Analysis CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="geospatial_analysis.csv",
    mime="text/csv"
)


# FINAL MESSAGE
st.divider()

st.success(
    "Geospatial Data Analysis Completed Successfully!"
)

st.caption(
    "Virtual Works Internship | Task 4"
)

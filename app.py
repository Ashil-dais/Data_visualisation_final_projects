import streamlit as st
import pandas as pd
import plotly.express as px
import re

# Set page configuration for a professional look
st.set_page_config(page_title="Laptop Market Analysis", layout="wide")

# --- DATA LOADING & CLEANING ---
@st.cache_data
def load_data():
    df = pd.read_csv('laptops.csv')
    
    # 1. Clean Price
    df['price'] = df['price'].str.replace('₹', '').str.replace(',', '').astype(float)
    
    # 2. Extract Brand
    df['Brand'] = df['title'].str.split().str[0]
    
    # 3. Clean RAM (numeric)
    df['RAM_GB'] = df['RAM'].str.extract('(\d+)').astype(float)
    
    # 4. Clean SSD (numeric)
    df['SSD_GB'] = df['SSD'].str.extract('(\d+)').astype(float)
    
    # 5. Simple Processor Tiering
    def get_tier(x):
        x = str(x).upper()
        if 'I7' in x or 'RYZEN 7' in x or 'M1' in x or 'M2' in x: return 'High-End'
        if 'I5' in x or 'RYZEN 5' in x: return 'Mid-Range'
        return 'Budget'
    df['Tier'] = df['Processor'].apply(get_tier)
    
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.header("🎯 Dashboard Filters")

# Slider 1: Price Range
max_p = int(df['price'].max())
min_p = int(df['price'].min())
price_range = st.sidebar.slider("Select Price Range (₹)", min_p, max_p, (min_p, max_p))

# Slider 2: RAM Filter (New Attraction)
ram_options = sorted(df['RAM_GB'].dropna().unique().astype(int))
ram_range = st.sidebar.select_slider("Select RAM Capacity (GB)", options=ram_options, value=(min(ram_options), max(ram_options)))

# Multi-select: Brands
brands = st.sidebar.multiselect("Select Brands", options=df['Brand'].unique(), default=['DELL', 'HP', 'ASUS', 'Lenovo', 'APPLE'])

# Filter Dataframe
mask = (df['Brand'].isin(brands)) & \
       (df['price'].between(price_range[0], price_range[1])) & \
       (df['RAM_GB'].between(ram_range[0], ram_range[1]))
filtered_df = df[mask]

# --- MAIN DASHBOARD ---
st.title(" Laptop Market Analytics Dashboard")
st.markdown("Interactive market insights based on hardware & software.")

# Key Metrics
m1, m2, m3 = st.columns(3)
m1.metric("Available Models", len(filtered_df))
m2.metric("Median Price", f"₹{filtered_df['price'].median():,.0f}")
m3.metric("Avg SSD Size", f"{filtered_df['SSD_GB'].mean():.0f} GB")

st.divider()

# --- 4 DIFFERENT CHARTS ---

col1, col2 = st.columns(2)

with col1:
    # Chart 1: Pie Chart (Market Share)
    st.subheader("1. Brand Market Share")
    fig1 = px.pie(filtered_df, names='Brand', hole=0.4, 
                  color_discrete_sequence=px.colors.qualitative.Pastel)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    # Chart 2: Scatter Plot (Relationship)
    st.subheader("2. Price vs. RAM Performance")
    fig2 = px.scatter(filtered_df, x='RAM_GB', y='price', color='Tier',
                      hover_data=['title'], size_max=15,
                      title="Correlation of RAM and Price")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

col3, col4 = st.columns(2)

with col3:
    # Chart 3: Box Plot (Distribution)
    st.subheader("3. Price Distribution by Brand")
    fig3 = px.box(filtered_df, x='Brand', y='price', color='Brand',
                  title="Price Spread Across Selected Brands")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    # Chart 4: Bar Chart (Comparison)
    st.subheader("4. Average Price by Processor Tier")
    avg_price_tier = filtered_df.groupby('Tier')['price'].mean().reset_index()
    fig4 = px.bar(avg_price_tier, x='Tier', y='price', color='Tier',
                  labels={'price': 'Average Price (₹)'},
                  text_auto='.2s')
    st.plotly_chart(fig4, use_container_width=True)

st.success("Analysis Complete. Subset of visualizations shown as per project requirements.")
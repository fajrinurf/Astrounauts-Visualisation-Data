import streamlit as st
import pandas as pd
import plotly.express as px

# Set page config
st.set_page_config(page_title="Astronauts Analytics Dashboard", layout="wide")

st.title("👨‍🚀 Astronauts Analytics Dashboard")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("astronauts.csv")
    # Some cleaning
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce')
    df['Group'] = pd.to_numeric(df['Group'], errors='coerce')
    df['Space Flight (hr)'] = pd.to_numeric(df['Space Flight (hr)'], errors='coerce')
    df['Space Walks (hr)'] = pd.to_numeric(df['Space Walks (hr)'], errors='coerce')
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("Filter Data")

# Filter by Status
status_options = df['Status'].dropna().unique().tolist()
selected_status = st.sidebar.multiselect("Select Status", status_options, default=status_options)

# Filter by Gender
gender_options = df['Gender'].dropna().unique().tolist()
selected_gender = st.sidebar.multiselect("Select Gender", gender_options, default=gender_options)

# Filter by Year Range
year_df = df.dropna(subset=['Year'])
if not year_df.empty:
    min_year = int(year_df['Year'].min())
    max_year = int(year_df['Year'].max())
else:
    min_year, max_year = 1950, 2024

selected_year_range = st.sidebar.slider("Select Year Range", min_year, max_year, (min_year, max_year))

# Apply Filters
filtered_df = df[
    (df['Status'].isin(selected_status)) &
    (df['Gender'].isin(selected_gender))
]

# Apply year filter (handling NaNs by excluding them if filtering is active, or we could include them if we wanted)
# Here we filter rows where Year is within range. Rows with NaN Year will be excluded.
filtered_df = filtered_df[
    (filtered_df['Year'] >= selected_year_range[0]) &
    (filtered_df['Year'] <= selected_year_range[1])
]

# Dashboard Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Astronauts", len(filtered_df))
col2.metric("Total Space Flights", filtered_df['Space Flights'].sum())
col3.metric("Total Flight Hours", f"{filtered_df['Space Flight (hr)'].sum():,.0f}")
col4.metric("Total Space Walks", filtered_df['Space Walks'].sum())

# Charts
st.markdown("### 📊 Demographics & Status")
c1, c2 = st.columns(2)

with c1:
    status_counts = filtered_df['Status'].value_counts().reset_index()
    status_counts.columns = ['Status', 'count']
    fig_status = px.bar(
        status_counts,
        x='Status', y='count',
        title="Astronauts by Status",
        color='Status'
    )
    st.plotly_chart(fig_status, width="stretch")

with c2:
    fig_gender = px.pie(
        filtered_df, names='Gender',
        title="Gender Distribution",
        hole=0.4
    )
    st.plotly_chart(fig_gender, width="stretch")


st.markdown("### 🚀 Missions Analysis")
c3, c4 = st.columns(2)

with c3:
    fig_flights = px.histogram(
        filtered_df, x='Space Flights',
        title="Distribution of Space Flights",
        nbins=20
    )
    st.plotly_chart(fig_flights, width="stretch")

with c4:
    fig_scatter = px.scatter(
        filtered_df, x='Space Flight (hr)', y='Space Walks (hr)',
        size='Space Flights', color='Status', hover_data=['Name'],
        title="Flight Hours vs Space Walks Hours"
    )
    st.plotly_chart(fig_scatter, width="stretch")

st.markdown("### 📅 Timeline Trends")
# Count astronauts by year
year_counts = filtered_df.groupby('Year').size().reset_index(name='Count')
fig_year = px.line(year_counts, x='Year', y='Count', title="Number of Astronauts Selected per Year", markers=True)
st.plotly_chart(fig_year, width="stretch")


# Data Table
with st.expander("View Raw Data"):
    st.dataframe(filtered_df)

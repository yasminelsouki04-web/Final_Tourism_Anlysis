import streamlit as st

st.title("Tourism Data Analysis")
import pandas as pd
import plotly.express as px

# CSV file URL
DATA_URL = "https://linked.aub.edu.lb/pkgcube/data/551015b5649368dd2612f795c2a9c2d8_20240902_115953.csv"
# Required for the 'ols' trendline in Plotly Express
import statsmodels

@st.cache_data
def load_data():
    """Load the data from the URL and cache it."""
    try:
        df = pd.read_csv(DATA_URL)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None

# Load data
data_load_state = st.text("Loading data...")
df = load_data()
if df is not None:
    data_load_state.text("Data loaded successfully!")

    # --- Show raw data ---
    if st.checkbox("Show raw data"):
        st.subheader("Raw data")
        st.write(df)

    # --- Sidebar filters ---
    st.sidebar.subheader("Filter Data")
    
    # Tourism Index filter (for all graphs)
    min_index = float(df["Tourism Index"].min())
    max_index = float(df["Tourism Index"].max())
    tourism_index_range = st.sidebar.slider(
        "Select Tourism Index Range",
        min_value=min_index,
        max_value=max_index,
        value=(min_index, max_index),
        step=0.1
    )

    # --- Filter data for Graph 1 and sort for animation ---
    filtered_df1 = df[
        (df["Tourism Index"] >= tourism_index_range[0]) &
        (df["Tourism Index"] <= tourism_index_range[1])
    ]
    
    # Sort the data for the animation to be in numerical order
    filtered_df1 = filtered_df1.sort_values(by="Total number of restaurants")
    
    # --- First plot: Hotels vs Tourism Index ---
    st.subheader("Hotels vs Tourism Index (Animated by Restaurants)")
    fig1 = px.scatter(
        filtered_df1,
        x="Total number of hotels",
        y="Tourism Index",
        color="Existence of touristic attractions prone to be exploited and developed - exists",
        opacity=0.65,
        animation_frame="Total number of restaurants",
        trendline='ols',
        trendline_color_override='darkblue',
        title="Relationship Between Hotels and Tourism Index"
    )
    st.plotly_chart(fig1)

    # --- Graph 1 Insights ---
    st.markdown("""
    ### Key Insights from the Scatter Plot

    * **Early Phase (Initial Restaurant Growth):** As the number of restaurants increases from 0 to around 12, the **Tourism Index** shows an increase. During this time, the total number of hotels does not increase. This suggests that the initial boost in a region's tourism appeal is driven by the growth of its dining scene.

    * **Secondary Phase (Accelerated Hotel and Index Growth):** When the number of restaurants grows above 12, both the total number of hotels and the **Tourism Index** begin to increase. This indicates that once a certain level of restaurant density is reached, it becomes more attractive for larger hotel investments, which in turn helps increase the overall tourism index.

    * **Summary:** The scatter plot reveals a two-stage relationship. Restaurant growth first builds the foundation for tourism. Only after a critical mass of restaurants is reached do hotels begin to develop, coinciding with continued growth in the Tourism Index.
    """)

    # --- Bar Chart ---
    st.subheader("Tourism Facilities per Attraction Type")
    
    # Change data from wide to long format
    df_melted = df.melt(
        id_vars=["Existence of touristic attractions prone to be exploited and developed - exists", "Observation URI"],
        value_vars=["Total number of hotels", "Total number of restaurants", "Total number of cafes", "Total number of guest houses"],
        var_name="Facility Type",
        value_name="Count"
    )

    # Create the animated bar chart
    fig2 = px.bar(
        df_melted,
        x="Facility Type",
        y="Count",
        color="Facility Type",
        animation_frame="Existence of touristic attractions prone to be exploited and developed - exists",
        hover_name="Observation URI",
        barmode="group",
        title="Tourism Facilities per Attraction Type"
    )

    # Display the chart
    st.plotly_chart(fig2, use_container_width=True)

    # --- Graph 2 Insights ---
    st.markdown("""
    ### Key Insights from the Bar Chart

    * **Attractions and Business Growth:** Places with tourist attractions have a lot more hotels, restaurants, and guesthouses. This shows that businesses are built where they can attract a lot of visitors.
    * **Cafes are Different:** Interestingly, there are more cafes in places that do not have the attractions we looked at. This means that cafes might be for local people or a different kind of visitor, not just big tourist crowds.
    * **Conclusion:** This reveals that investment and business activity in the tourism sector are highly dependent on a core attraction to draw visitors. However, investments in cafes might be driven by local demand rather than tourist attractions.
    """)

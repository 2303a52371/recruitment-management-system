import streamlit as st
import pandas as pd

# --- Page Configuration ---
st.set_page_config(
    page_title="RMS Project Dashboard",
    page_icon="🚀",
    layout="wide"
)

# --- Load Data ---
# This function loads the CSV file and caches it so it doesn't reload on every interaction.
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('rms_stories.csv')
        return df
    except FileNotFoundError:
        st.error("Error: 'rms_stories.csv' not found. Make sure it's in the same folder as this app.")
        return pd.DataFrame() # Return empty dataframe on error

df = load_data()

# --- Main Dashboard ---
st.title("🚀 Recruitment Management System - Project Dashboard")
st.markdown("An interactive dashboard to view the project backlog from `rms_stories.csv`.")

if not df.empty:
    # --- Sidebar Filters ---
    st.sidebar.header("Filter Backlog:")
    
    # Filter by Sprint
    sprint_list = ["All"] + sorted(df['Sprint'].unique().tolist())
    selected_sprint = st.sidebar.selectbox("Sprint", sprint_list)

    # Filter by Assignee
    assignee_list = ["All"] + sorted(df['Assignee'].unique().tolist())
    selected_assignee = st.sidebar.selectbox("Assignee", assignee_list)

    # Filter by Priority
    priority_list = sorted(df['Priority'].unique().tolist())
    selected_priorities = st.sidebar.multiselect("Priority", priority_list, default=priority_list)

    # --- Filtering Logic ---
    filtered_df = df.copy()
    if selected_sprint != "All":
        filtered_df = filtered_df[filtered_df['Sprint'] == selected_sprint]
    if selected_assignee != "All":
        filtered_df = filtered_df[filtered_df['Assignee'] == selected_assignee]
    if selected_priorities:
        filtered_df = filtered_df[filtered_df['Priority'].isin(selected_priorities)]

    # --- Key Metrics ---
    st.subheader("Project Overview")
    total_stories = len(df)
    total_points = df['Story Points'].sum()
    sprint1_points = df[df['Sprint'] == 'Sprint 1']['Story Points'].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total User Stories", f"{total_stories}")
    col2.metric("Total Story Points", f"{total_points}")
    col3.metric("Sprint 1 Points", f"{sprint1_points}")

    st.markdown("---")

    # --- Display Filtered Data ---
    st.subheader("Filtered Project Backlog")
    st.dataframe(filtered_df)

    # --- Visualizations ---
    st.subheader("Visualizations")
    
    # Chart: Story Points per Assignee
    points_by_assignee = df.groupby('Assignee')['Story Points'].sum().sort_values()
    st.bar_chart(points_by_assignee)
    st.caption("Total Story Points assigned to each team member.")

else:
    st.warning("Could not display dashboard because the data file is missing or empty.")
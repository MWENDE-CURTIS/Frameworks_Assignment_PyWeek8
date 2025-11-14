import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import random
from datetime import datetime, timedelta

# Set up Streamlit page configuration
st.set_page_config(
    page_title="CORD-19 Metadata Analysis",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 1. DATA SIMULATION (To replace large file loading) ---
@st.cache_data
def load_simulated_data(n_rows=500):
    """
    Simulates a small dataset resembling the CORD-19 metadata.csv structure 
    since the real file is too large to include here.
    """
    st.info(f"Simulating CORD-19 metadata with {n_rows} rows...")
    
    start_date = datetime(2019, 12, 1)
    
    data = {
        'paper_id': [f'p{i:04d}' for i in range(n_rows)],
        'title': [f'Study on {random.choice(["Viral Spread", "Vaccine Efficacy", "Lockdown Impact", "Genetic Markers"])} {i}' for i in range(n_rows)],
        'abstract': [
            ' '.join(random.choices(['The research aims to determine', 'Findings show a significant correlation', 'Future work is needed to validate'], k=10)) 
            if random.random() > 0.1 else None for _ in range(n_rows) # Simulate 10% missing abstracts
        ],
        'publish_time': [(start_date + timedelta(days=random.randint(1, 450))).strftime('%Y-%m-%d') for _ in range(n_rows)],
        'journal': random.choices(['Nature', 'Lancet', 'NEJM', 'JAMA', 'Virology Today', 'Preprints'], k=n_rows),
        'source_x': random.choices(['PMC', 'WHO', 'medRxiv', 'bioRxiv'], k=n_rows)
    }
    
    df = pd.DataFrame(data)
    
    # --- 2. BASIC DATA CLEANING ---
    
    # Convert 'publish_time' to datetime objects
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    
    # Handle missing abstracts: Fill missing abstracts with a placeholder.
    df['abstract'].fillna('[No Abstract Provided]', inplace=True)
    
    # Add year and month columns for time-series visualization
    df['year'] = df['publish_time'].dt.year
    df['month'] = df['publish_time'].dt.to_period('M')

    return df.dropna(subset=['publish_time']) # Drop rows where date conversion failed

# --- 3. STREAMLIT APPLICATION LAYOUT ---

def run_app():
    """Runs the Streamlit application logic."""
    st.title("🔬 CORD-19 Research Metadata Analysis")
    st.markdown("## Data Exploration and Visualization")
    st.markdown("This application analyzes a simulated subset of the CORD-19 research metadata.")

    # Load data using caching
    df = load_simulated_data()

    if df.empty:
        st.error("Data could not be loaded or is empty.")
        return

    # --- Data Exploration (Task 1) ---
    st.header("1. Data Snapshot")
    st.markdown("#### Initial Inspection (.head())")
    st.dataframe(df.head())

    st.markdown("#### Data Structure (.info() summary)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Papers", len(df))
    col2.metric("Features/Columns", len(df.columns))
    col3.metric("Time Span", f"{df['publish_time'].min().year} - {df['publish_time'].max().year}")

    st.subheader("Missing Value Handling Summary")
    st.write(f"Missing abstracts were filled with '[No Abstract Provided]'.")
    st.markdown("---")

    # --- Basic Data Analysis (Task 2) ---
    st.header("2. Basic Data Analysis")
    
    st.subheader("Top 5 Journals by Publication Count")
    top_journals = df['journal'].value_counts().nlargest(5)
    st.dataframe(top_journals)

    st.markdown("---")

    # --- Data Visualization (Task 3) ---
    st.header("3. Key Visualizations")
    
    # Set Seaborn style for better charts
    sns.set_style("whitegrid")
    
    # Plot 1: Line Chart (Trend over Time)
    st.subheader("Publication Trend Over Time (Monthly)")
    
    # Group by month and count
    monthly_counts = df.groupby('month').size().to_frame('Paper Count')
    monthly_counts.index = monthly_counts.index.to_timestamp() # Convert PeriodIndex to Timestamp for plotting

    fig1, ax1 = plt.subplots(figsize=(10, 5))
    sns.lineplot(data=monthly_counts, x=monthly_counts.index, y='Paper Count', ax=ax1, 
                 color='#1f77b4', linewidth=3)
    ax1.set_title('Line Chart: CORD-19 Papers Published Monthly', fontsize=16)
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Number of Papers')
    plt.xticks(rotation=45)
    st.pyplot(fig1)

    # Plot 2: Bar Chart (Top Journals)
    st.subheader("Top 5 Journals by Volume")
    
    fig2, ax2 = plt.subplots(figsize=(10, 5))
    sns.barplot(x=top_journals.index, y=top_journals.values, ax=ax2, 
                palette='viridis')
    ax2.set_title('Bar Chart: Top 5 Publishing Journals', fontsize=16)
    ax2.set_xlabel('Journal Name')
    ax2.set_ylabel('Total Papers')
    plt.xticks(rotation=15)
    st.pyplot(fig2)

# Execute the application
if __name__ == '__main__':
    run_app()
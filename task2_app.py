import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Page configuration
st.set_page_config(page_title="Unemployment Analysis Dashboard", layout="wide")

# Inject Custom CSS for Black/Dark Background (Including Sidebar Fix)
st.markdown(
    """
    <style>
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }
    /* Sidebar Dark Mode Fix */
    [data-testid="stSidebar"] {
        background-color: #111827 !important;
    }
    div[data-testid="stMetric"] {
        background-color: #1f2937;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #374151;
    }
    h1, h2, h3, p, span, label {
        color: #ffffff !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Custom Title
st.title("📊 Unemployment Analysis with Python (Covid-19 Impact)")
st.markdown("Developed as part of **CodeAlpha Data Science Internship**")
st.markdown("---")

# Load Dataset Safely
@st.cache_data
def load_data():
    df = pd.read_csv("Unemployment_Rate_upto_11_2020.csv")
    df.columns = df.columns.str.strip()
    df['Date'] = pd.to_datetime(df['Date'].str.strip(), format='%d-%m-%Y')
    df['Month_Name'] = df['Date'].dt.strftime('%B')
    df['Month_Num'] = df['Date'].dt.month
    return df

try:
    df = load_data()
    
    # Sidebar Filters
    st.sidebar.header("Filter Options")
    all_regions = ["All India"] + list(df['Region'].unique())
    selected_region = st.sidebar.selectbox("Select State/Region", all_regions)
    
    if selected_region == "All India":
        filtered_df = df
    else:
        filtered_df = df[df['Region'] == selected_region]

    # Metrics Section
    st.subheader(f"📈 Key Statistics: {selected_region}")
    col1, col2, col3 = st.columns(3)
    
    avg_unemp = filtered_df['Estimated Unemployment Rate (%)'].mean()
    avg_employed = filtered_df['Estimated Employed'].mean()
    avg_labour = filtered_df['Estimated Labour Participation Rate (%)'].mean()
    
    col1.metric("Avg Unemployment Rate", f"{avg_unemp:.2f}%")
    col2.metric("Avg Employed Population", f"{avg_employed:,.0f}")
    col3.metric("Avg Labour Participation Rate", f"{avg_labour:.2f}%")
    
    st.markdown("---")
    
    # Tab layout for Visualizations
    tab1, tab2, tab3 = st.tabs(["📉 Covid-19 Impact Timeline", "🗺️ State-wise Analysis", "🔍 Detailed Insights"])
    
    # Switch Matplotlib to dark mode style
    plt.style.use('dark_background')
    
    with tab1:
        st.subheader(f"The Shock of 2020: Covid-19 Lockdown Impact ({selected_region})")
        st.write("Notice the massive spike in unemployment during **April and May 2020** due to strict lockdowns.")
        
        monthly_trend = filtered_df.groupby(['Month_Num', 'Month_Name'])['Estimated Unemployment Rate (%)'].mean().reset_index()
        monthly_trend = monthly_trend.sort_values('Month_Num')
        
        fig, ax = plt.subplots(figsize=(10, 4.5))
        sns.lineplot(data=monthly_trend, x='Month_Name', y='Estimated Unemployment Rate (%)', marker='o', color='#ff4b4b', linewidth=2.5, ax=ax)
        ax.set_title(f"Average Unemployment Rate in {selected_region} Across 2020", fontsize=12, fontweight='bold')
        ax.set_xlabel("Months (2020)")
        ax.set_ylabel("Unemployment Rate (%)")
        ax.grid(True, linestyle='--', alpha=0.3)
        
        if 'April' in monthly_trend['Month_Name'].values:
            ax.axvspan('April', 'May', color='red', alpha=0.25, label='Strict Lockdown Peak')
            ax.legend()
        
        fig.patch.set_facecolor('#0e1117')
        ax.set_facecolor('#0e1117')
        st.pyplot(fig)

    with tab2:
        st.subheader("Hardest Hit States during 2020")
        st.write("This graph displays an overall comparison across India so you can see which states were affected the most.")
        
        state_unemp = df.groupby('Region')['Estimated Unemployment Rate (%)'].mean().sort_values(ascending=False).reset_index()
        
        fig2, ax2 = plt.subplots(figsize=(12, 6))
        sns.barplot(data=state_unemp, x='Estimated Unemployment Rate (%)', y='Region', palette='coolwarm', ax=ax2)
        ax2.set_title("Average Unemployment Rate by State (Jan - Nov 2020)", fontsize=13, fontweight='bold')
        ax2.set_xlabel("Unemployment Rate (%)")
        ax2.set_ylabel("State / Region")
        
        fig2.patch.set_facecolor('#0e1117')
        ax2.set_facecolor('#0e1117')
        st.pyplot(fig2)
        
    with tab3:
        st.subheader("Data Overview & Observations")
        st.write(f"Here is the filtered raw data for {selected_region}:")
        st.dataframe(filtered_df[['Region', 'Date', 'Estimated Unemployment Rate (%)', 'Estimated Employed', 'Estimated Labour Participation Rate (%)']], use_container_width=True)
        
        st.markdown("""
        ### 💡 Economic Insights:
        * **Lockdown Spike:** Nationwide unemployment crossed **22%** instantly in April/May 2020 due to sudden economic halts.
        * **Regional Disparity:** States like **Haryana** and **Tripura** recorded the highest average unemployment rates during this crisis.
        * **Recovery Curve:** Post-June 2020, as unlock phases started, the rate gradually started recovering back to single digits.
        """)

except FileNotFoundError:
    st.error("Error: 'Unemployment_Rate_upto_11_2020.csv' file not found in the current folder.")
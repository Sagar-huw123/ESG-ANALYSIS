import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import os
import sys

# Add utils to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

try:
    from data_loader import load_esg_data
    from esg_calculator import calculate_esg_scores, benchmark_analysis
    from visualization import create_esg_dashboard, create_peer_comparison
    from reporting import generate_esg_report
except ImportError:
    st.error("Error importing utility modules. Please check the utils folder structure.")

# Page configuration
st.set_page_config(
    page_title="GreenLens AI - ESG Intelligence Platform",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS
def load_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f8f0;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #2E8B57;
        margin: 0.5rem 0;
    }
    .esg-pillar {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .environment { background-color: #e8f5e8; border-left: 5px solid #4CAF50; }
    .social { background-color: #e3f2fd; border-left: 5px solid #2196F3; }
    .governance { background-color: #f3e5f5; border-left: 5px solid #9C27B0; }
    </style>
    """, unsafe_allow_html=True)


def main():
    load_css()

    # Sidebar
    st.sidebar.title("🌱 GreenLens AI")
    st.sidebar.markdown("---")

    menu_options = [
        "ESG Dashboard",
        "Peer Benchmarking",
        "Reporting",
        "Data Management",
        "Risk Analysis"
    ]
    selected_menu = st.sidebar.selectbox("Select Module", menu_options)

    # Load data
    @st.cache_data
    def load_data():
        try:
            data_path = "data/greenlens_esg_dataset.xlsx"
            if os.path.exists(data_path):
                return load_esg_data(data_path)
            else:
                st.error(f"Data file not found at {data_path}")
                return pd.DataFrame()
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()

    df = load_data()

    if df.empty:
        st.warning("No data loaded. Please check your data file.")
        return

    if selected_menu == "ESG Dashboard":
        show_esg_dashboard(df)
    elif selected_menu == "Peer Benchmarking":
        show_benchmarking(df)
    elif selected_menu == "Reporting":
        show_reporting(df)
    elif selected_menu == "Data Management":
        show_data_management(df)
    elif selected_menu == "Risk Analysis":
        show_risk_analysis(df)


def show_esg_dashboard(df):
    st.markdown('<div class="main-header">🌱 GreenLens AI - ESG Intelligence Dashboard</div>', unsafe_allow_html=True)

    # Filters
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        companies = st.multiselect("Select Companies", df['company_name'].unique(),
                                   default=df['company_name'].unique()[:2])
    with col2:
        years = st.multiselect("Select Years", sorted(df['year'].unique()), default=sorted(df['year'].unique()))
    with col3:
        regions = st.multiselect("Select Regions", df['region'].unique(), default=df['region'].unique())
    with col4:
        departments = st.multiselect("Select Departments", df['department'].unique(), default=df['department'].unique())

    # Filter data
    filtered_df = df[
        (df['company_name'].isin(companies)) &
        (df['year'].isin(years)) &
        (df['region'].isin(regions)) &
        (df['department'].isin(departments))
        ]

    if filtered_df.empty:
        st.warning("No data matches the selected filters.")
        return

    # Calculate ESG scores
    try:
        esg_scores = calculate_esg_scores(filtered_df)
    except Exception as e:
        st.error(f"Error calculating ESG scores: {str(e)}")
        return

    # Key Metrics
    st.subheader("📊 Key ESG Metrics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        avg_esg = esg_scores['esg_score'].mean()
        st.metric("Average ESG Score", f"{avg_esg:.1f}")

    with col2:
        avg_emissions = filtered_df['scope1_emissions_tco2e'].mean()
        st.metric("Avg Scope 1 Emissions (tCO2e)", f"{avg_emissions:.0f}")

    with col3:
        renewable_share = filtered_df['renewable_energy_share_pct'].mean() * 100
        st.metric("Renewable Energy %", f"{renewable_share:.1f}%")

    with col4:
        gender_equity = filtered_df['pay_equity_ratio_female_to_male'].mean()
        st.metric("Gender Pay Equity Ratio", f"{gender_equity:.3f}")

    # ESG Pillars
    st.subheader("🏛️ ESG Pillar Performance")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="esg-pillar environment">', unsafe_allow_html=True)
        st.subheader("🌍 Environmental")
        env_metrics = {
            "Carbon Intensity": f"{filtered_df['emissions_intensity_tco2e_per_musd'].mean():.2f} tCO2e/MUSD",
            "Renewable Energy": f"{filtered_df['renewable_energy_share_pct'].mean() * 100:.1f}%",
            "Water Recycling": f"{filtered_df['water_recycled_pct'].mean() * 100:.1f}%",
            "Waste Recycling": f"{filtered_df['waste_recycled_pct'].mean() * 100:.1f}%"
        }
        for metric, value in env_metrics.items():
            st.write(f"**{metric}:** {value}")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="esg-pillar social">', unsafe_allow_html=True)
        st.subheader("👥 Social")
        social_metrics = {
            "Female Representation": f"{filtered_df['female_pct'].mean() * 100:.1f}%",
            "Employee Engagement": f"{filtered_df['employee_engagement_score'].mean():.1f}",
            "Training Hours": f"{filtered_df['avg_training_hours_per_employee'].mean():.1f} hrs",
            "Lost Time Incidents": f"{filtered_df['lost_time_incident_rate'].mean():.2f}"
        }
        for metric, value in social_metrics.items():
            st.write(f"**{metric}:** {value}")
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="esg-pillar governance">', unsafe_allow_html=True)
        st.subheader("⚖️ Governance")
        gov_metrics = {
            "Board Diversity": f"{filtered_df['board_gender_diversity_pct'].mean() * 100:.1f}%",
            "Independent Directors": f"{filtered_df['independent_directors_pct'].mean() * 100:.1f}%",
            "Anti-Corruption Training": f"{filtered_df['anti_corruption_training_pct'].mean() * 100:.1f}%",
            "ESG Policy Coverage": f"{filtered_df['esg_policy_coverage_pct'].mean() * 100:.1f}%"
        }
        for metric, value in gov_metrics.items():
            st.write(f"**{metric}:** {value}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Visualizations
    st.subheader("📈 ESG Performance Trends")

    # Time series of ESG scores
    try:
        fig_trend = px.line(esg_scores, x='year', y='esg_score', color='company_name',
                            title="ESG Score Trend Over Time")
        st.plotly_chart(fig_trend, use_container_width=True)
    except Exception as e:
        st.error(f"Error creating trend chart: {str(e)}")

    # Emissions breakdown
    col1, col2 = st.columns(2)

    with col1:
        try:
            emissions_data = filtered_df.groupby('company_name')[
                ['scope1_emissions_tco2e', 'scope2_emissions_tco2e', 'scope3_emissions_tco2e']].mean().reset_index()
            fig_emissions = px.bar(emissions_data, x='company_name',
                                   y=['scope1_emissions_tco2e', 'scope2_emissions_tco2e', 'scope3_emissions_tco2e'],
                                   title="Emissions by Scope and Company",
                                   barmode='group')
            st.plotly_chart(fig_emissions, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating emissions chart: {str(e)}")

    with col2:
        try:
            # Diversity metrics
            diversity_data = filtered_df.groupby('company_name')[['female_pct', 'minority_pct']].mean().reset_index()
            fig_diversity = px.bar(diversity_data, x='company_name',
                                   y=['female_pct', 'minority_pct'],
                                   title="Diversity Metrics by Company",
                                   barmode='group')
            st.plotly_chart(fig_diversity, use_container_width=True)
        except Exception as e:
            st.error(f"Error creating diversity chart: {str(e)}")


def show_benchmarking(df):
    st.markdown('<div class="main-header">📊 ESG Peer Benchmarking</div>', unsafe_allow_html=True)

    try:
        # Benchmarking analysis
        benchmark_results = benchmark_analysis(df)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Industry Comparison")
            fig_industry = px.box(benchmark_results, x='industry', y='esg_score',
                                  title="ESG Score Distribution by Industry")
            st.plotly_chart(fig_industry, use_container_width=True)

        with col2:
            st.subheader("Regional Performance")
            fig_region = px.box(benchmark_results, x='region', y='esg_score',
                                title="ESG Score Distribution by Region")
            st.plotly_chart(fig_region, use_container_width=True)

        # Detailed comparison table
        st.subheader("Detailed Benchmarking Table")
        comparison_table = benchmark_results.pivot_table(
            index='company_name',
            columns='year',
            values='esg_score'
        ).round(2)
        st.dataframe(comparison_table)

    except Exception as e:
        st.error(f"Error in benchmarking analysis: {str(e)}")


def show_reporting(df):
    st.markdown('<div class="main-header">📋 ESG Reporting</div>', unsafe_allow_html=True)

    st.subheader("Generate ESG Reports")

    col1, col2 = st.columns(2)

    with col1:
        report_type = st.selectbox("Select Report Framework",
                                   ["GRI Standards", "SASB", "BRSR", "TCFD"])

        company = st.selectbox("Select Company", df['company_name'].unique())
        year = st.selectbox("Select Year", sorted(df['year'].unique()))

    with col2:
        st.info("""
        **Available Frameworks:**
        - GRI Standards: Comprehensive sustainability reporting
        - SASB: Industry-specific material topics
        - BRSR: Business Responsibility & Sustainability Reporting
        - TCFD: Climate-related financial disclosures
        """)

    if st.button("Generate Report"):
        with st.spinner("Generating ESG Report..."):
            try:
                report_path = generate_esg_report(df, company, year, report_type)
                st.success(f"Report generated successfully!")

                with open(report_path, "rb") as file:
                    st.download_button(
                        label="Download Report",
                        data=file,
                        file_name=f"ESG_Report_{company}_{year}_{report_type.replace(' ', '_')}.pdf",
                        mime="application/pdf"
                    )
            except Exception as e:
                st.error(f"Error generating report: {str(e)}")


def show_data_management(df):
    st.markdown('<div class="main-header">💾 Data Management</div>', unsafe_allow_html=True)

    st.subheader("ESG Data Overview")
    st.dataframe(df.head(100))

    st.subheader("Data Quality Assessment")

    try:
        # Data completeness
        completeness = (1 - df.isnull().sum() / len(df)) * 100
        fig_completeness = px.bar(x=completeness.index, y=completeness.values,
                                  title="Data Completeness by Metric (%)")
        st.plotly_chart(fig_completeness, use_container_width=True)
    except Exception as e:
        st.error(f"Error creating data quality chart: {str(e)}")

    st.subheader("Upload New Data")
    uploaded_file = st.file_uploader("Upload ESG Data (Excel)", type=['xlsx'])
    if uploaded_file:
        try:
            new_data = pd.read_excel(uploaded_file)
            st.success(f"Uploaded {len(new_data)} records")
            st.dataframe(new_data.head())
        except Exception as e:
            st.error(f"Error reading uploaded file: {str(e)}")


def show_risk_analysis(df):
    st.markdown('<div class="main-header">⚠️ ESG Risk Analysis</div>', unsafe_allow_html=True)

    try:
        # Risk indicators
        risk_indicators = {
            "High Emissions Intensity": df['emissions_intensity_tco2e_per_musd'] > 20,
            "Low Renewable Energy": df['renewable_energy_share_pct'] < 0.2,
            "High Employee Turnover": df['employee_turnover_pct'] > 0.2,
            "Low Board Diversity": df['board_gender_diversity_pct'] < 0.3,
            "High Controversy Level": df['controversy_level_0_low_3_high'] >= 2
        }

        risk_summary = {}
        for risk_name, condition in risk_indicators.items():
            risk_summary[risk_name] = condition.sum()

        fig_risks = px.bar(x=list(risk_summary.keys()), y=list(risk_summary.values()),
                           title="ESG Risk Indicators Count")
        st.plotly_chart(fig_risks, use_container_width=True)

        # Risk by company
        st.subheader("Risk Exposure by Company")
        company_risks = df.groupby('company_name').agg({
            'emissions_intensity_tco2e_per_musd': 'mean',
            'controversy_level_0_low_3_high': 'mean',
            'employee_turnover_pct': 'mean'
        }).round(3)

        st.dataframe(company_risks.style.background_gradient(cmap='Reds'))

    except Exception as e:
        st.error(f"Error in risk analysis: {str(e)}")


if __name__ == "__main__":
    main()
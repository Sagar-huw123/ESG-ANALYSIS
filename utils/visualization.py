import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def create_esg_dashboard(df, company=None):
    """Create comprehensive ESG dashboard"""

    try:
        if company:
            df = df[df['company_name'] == company]

        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('ESG Score Trend', 'Emissions by Scope',
                            'Diversity Metrics', 'Energy Consumption'),
            specs=[[{"type": "scatter"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )

        # ESG Score Trend
        esg_trend = df.groupby('year')['esg_score'].mean().reset_index()
        fig.add_trace(
            go.Scatter(x=esg_trend['year'], y=esg_trend['esg_score'],
                       name='ESG Score', line=dict(color='green')),
            row=1, col=1
        )

        # Emissions by Scope
        emissions = df[['scope1_emissions_tco2e', 'scope2_emissions_tco2e',
                        'scope3_emissions_tco2e']].mean()
        fig.add_trace(
            go.Bar(x=emissions.index, y=emissions.values,
                   marker_color=['red', 'orange', 'yellow']),
            row=1, col=2
        )

        # Diversity Metrics
        diversity = df[['female_pct', 'minority_pct']].mean() * 100
        fig.add_trace(
            go.Bar(x=diversity.index, y=diversity.values,
                   marker_color=['pink', 'lightblue']),
            row=2, col=1
        )

        # Energy Consumption
        energy_trend = df.groupby('year')['energy_consumption_mwh'].mean().reset_index()
        fig.add_trace(
            go.Scatter(x=energy_trend['year'], y=energy_trend['energy_consumption_mwh'],
                       name='Energy Consumption', line=dict(color='blue')),
            row=2, col=2
        )

        fig.update_layout(height=600, showlegend=False, title_text="ESG Performance Dashboard")
        return fig

    except Exception as e:
        raise Exception(f"Error creating ESG dashboard: {str(e)}")


def create_peer_comparison(df, selected_company):
    """Create peer comparison visualization"""

    try:
        companies = df['company_name'].unique()
        comparison_data = []

        for company in companies:
            company_data = df[df['company_name'] == company]
            avg_esg = company_data['esg_score'].mean()
            comparison_data.append({
                'company': company,
                'esg_score': avg_esg,
                'is_selected': company == selected_company
            })

        comparison_df = pd.DataFrame(comparison_data)

        fig = px.bar(comparison_df, x='company', y='esg_score',
                     color='is_selected',
                     title="Peer ESG Score Comparison",
                     color_discrete_map={True: '#2E8B57', False: '#CCCCCC'})

        return fig

    except Exception as e:
        raise Exception(f"Error creating peer comparison: {str(e)}")
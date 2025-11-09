import pandas as pd
import numpy as np


def calculate_esg_scores(df):
    """Calculate comprehensive ESG scores"""

    try:
        # Environmental Score (40% weight)
        environmental_metrics = {
            'emissions_intensity': normalize_metric(df['emissions_intensity_tco2e_per_musd'], False),
            'renewable_energy': normalize_metric(df['renewable_energy_share_pct'], True),
            'water_recycling': normalize_metric(df['water_recycled_pct'], True),
            'waste_recycling': normalize_metric(df['waste_recycled_pct'], True)
        }
        environmental_score = (
                                      environmental_metrics['emissions_intensity'] * 0.3 +
                                      environmental_metrics['renewable_energy'] * 0.3 +
                                      environmental_metrics['water_recycling'] * 0.2 +
                                      environmental_metrics['waste_recycling'] * 0.2
                              ) * 40

        # Social Score (35% weight)
        social_metrics = {
            'employee_engagement': normalize_metric(df['employee_engagement_score'], True),
            'gender_diversity': normalize_metric(df['female_pct'], True),
            'minority_diversity': normalize_metric(df['minority_pct'], True),
            'training_hours': normalize_metric(df['avg_training_hours_per_employee'], True),
            'pay_equity': normalize_metric(df['pay_equity_ratio_female_to_male'], True),
            'safety': normalize_metric(1 - df['lost_time_incident_rate'], True)
        }
        social_score = (
                               social_metrics['employee_engagement'] * 0.25 +
                               social_metrics['gender_diversity'] * 0.2 +
                               social_metrics['minority_diversity'] * 0.15 +
                               social_metrics['training_hours'] * 0.15 +
                               social_metrics['pay_equity'] * 0.15 +
                               social_metrics['safety'] * 0.1
                       ) * 35

        # Governance Score (25% weight)
        governance_metrics = {
            'board_diversity': normalize_metric(df['board_gender_diversity_pct'], True),
            'independent_directors': normalize_metric(df['independent_directors_pct'], True),
            'anti_corruption': normalize_metric(df['anti_corruption_training_pct'], True),
            'esg_policy': normalize_metric(df['esg_policy_coverage_pct'], True),
            'whistleblower': normalize_metric(1 - (df['whistleblower_reports'] / 10), True)  # Normalize reports
        }
        governance_score = (
                                   governance_metrics['board_diversity'] * 0.25 +
                                   governance_metrics['independent_directors'] * 0.25 +
                                   governance_metrics['anti_corruption'] * 0.2 +
                                   governance_metrics['esg_policy'] * 0.2 +
                                   governance_metrics['whistleblower'] * 0.1
                           ) * 25

        # Calculate total ESG score
        total_score = environmental_score + social_score + governance_score

        # Create results dataframe
        results = df[['company_name', 'year', 'quarter', 'region', 'department']].copy()
        results['environmental_score'] = environmental_score
        results['social_score'] = social_score
        results['governance_score'] = governance_score
        results['esg_score'] = total_score

        return results

    except Exception as e:
        raise Exception(f"Error calculating ESG scores: {str(e)}")


def normalize_metric(series, positive=True):
    """Normalize metric to 0-1 scale"""
    try:
        if positive:
            return (series - series.min()) / (series.max() - series.min())
        else:
            return 1 - ((series - series.min()) / (series.max() - series.min()))
    except Exception as e:
        raise Exception(f"Error normalizing metric: {str(e)}")


def benchmark_analysis(df):
    """Perform benchmarking analysis against peers"""
    try:
        esg_scores = calculate_esg_scores(df)

        # Add industry information if available
        if 'industry' in df.columns:
            industry_mapping = df[['company_name', 'industry']].drop_duplicates()
            esg_scores = esg_scores.merge(industry_mapping, on='company_name', how='left')

        return esg_scores
    except Exception as e:
        raise Exception(f"Error in benchmarking analysis: {str(e)}")
import pandas as pd
import numpy as np


def load_esg_data(file_path):
    """Load and preprocess ESG data"""
    try:
        df = pd.read_excel(file_path)
        return preprocess_data(df)
    except Exception as e:
        raise Exception(f"Error loading data from {file_path}: {str(e)}")


def preprocess_data(df):
    """Clean and preprocess ESG data"""
    df_clean = df.copy()

    # Handle missing values
    numeric_columns = df_clean.select_dtypes(include=[np.number]).columns
    df_clean[numeric_columns] = df_clean[numeric_columns].fillna(df_clean[numeric_columns].mean())

    # Convert percentage columns if they appear to be in percentage form
    percentage_columns = [col for col in df_clean.columns if 'pct' in col.lower() or 'ratio' in col.lower()]

    for col in percentage_columns:
        if col in df_clean.columns:
            # If values are greater than 1, assume they're percentages and convert to decimal
            if df_clean[col].max() > 1:
                df_clean[col] = df_clean[col] / 100

    return df_clean


def filter_data(df, companies=None, years=None, regions=None, departments=None):
    """Filter data based on selected criteria"""
    filtered_df = df.copy()

    if companies:
        filtered_df = filtered_df[filtered_df['company_name'].isin(companies)]
    if years:
        filtered_df = filtered_df[filtered_df['year'].isin(years)]
    if regions:
        filtered_df = filtered_df[filtered_df['region'].isin(regions)]
    if departments:
        filtered_df = filtered_df[filtered_df['department'].isin(departments)]

    return filtered_df
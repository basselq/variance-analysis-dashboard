"""
Variance calculation engine for financial analysis.
"""

import pandas as pd
from datetime import datetime
from typing import Literal


def calculate_variance(budget: float, actual: float) -> float:
    """Calculate basic variance (Budget - Actual)."""
    return budget - actual


def calculate_variance_percent(budget: float, actual: float) -> float:
    """Calculate variance as percentage of budget."""
    if budget == 0:
        return 0.0
    return ((budget - actual) / abs(budget)) * 100


def aggregate_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate variance data by account category.
    """
    if df.empty:
        return df
    
    # Determine which columns to aggregate based on available columns
    if 'budget_amount' in df.columns:
        agg_cols = {
            'budget_amount': 'sum',
            'actual_amount': 'sum',
            'variance': 'sum'
        }
    elif 'ytd_budget' in df.columns:
        # Full year view mode
        agg_cols = {
            'full_year_budget': 'sum',
            'ytd_budget': 'sum',
            'ytd_actual': 'sum',
            'ytd_variance': 'sum'
        }
    else:
        return df
        
    agg = df.groupby(['account_category', 'account_type']).agg(agg_cols).reset_index()
    
    # Calculate variance percentage
    if 'budget_amount' in agg.columns:
        agg['variance_pct'] = agg.apply(
            lambda row: calculate_variance_percent(row['budget_amount'], row['actual_amount']),
            axis=1
        )
    elif 'ytd_budget' in agg.columns:
        agg['variance'] = agg['ytd_variance']  # For compatibility with charts
        agg['variance_pct'] = agg.apply(
            lambda row: calculate_variance_percent(row['ytd_budget'], row['ytd_actual']),
            axis=1
        )
    
    # Determine favorable/unfavorable
    def is_favorable(row):
        if row['account_type'] == 'Credit':
            if 'actual_amount' in row:
                return row['actual_amount'] >= row.get('budget_amount', 0)
            return row.get('ytd_actual', 0) >= row.get('ytd_budget', 0)
        if 'actual_amount' in row:
            return row['actual_amount'] <= row.get('budget_amount', 0)
        return row.get('ytd_actual', 0) <= row.get('ytd_budget', 0)
    
    agg['is_favorable'] = agg.apply(is_favorable, axis=1)
    
    return agg


def aggregate_by_subcategory(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregate variance data by account subcategory.
    """
    if df.empty:
        return df
    
    # Determine which columns to aggregate based on available columns
    if 'budget_amount' in df.columns:
        agg_cols = {
            'budget_amount': 'sum',
            'actual_amount': 'sum',
            'variance': 'sum'
        }
    elif 'ytd_budget' in df.columns:
        # Full year view mode
        agg_cols = {
            'full_year_budget': 'sum',
            'ytd_budget': 'sum',
            'ytd_actual': 'sum',
            'ytd_variance': 'sum'
        }
    else:
        return df
        
    agg = df.groupby(['account_category', 'account_subcategory', 'account_type']).agg(agg_cols).reset_index()
    
    # Calculate variance percentage
    if 'budget_amount' in agg.columns:
        agg['variance_pct'] = agg.apply(
            lambda row: calculate_variance_percent(row['budget_amount'], row['actual_amount']),
            axis=1
        )
    elif 'ytd_budget' in agg.columns:
        agg['variance'] = agg['ytd_variance']  # For compatibility with charts
        agg['variance_pct'] = agg.apply(
            lambda row: calculate_variance_percent(row['ytd_budget'], row['ytd_actual']),
            axis=1
        )
    
    def is_favorable(row):
        if row['account_type'] == 'Credit':
            if 'actual_amount' in row:
                return row['actual_amount'] >= row.get('budget_amount', 0)
            return row.get('ytd_actual', 0) >= row.get('ytd_budget', 0)
        if 'actual_amount' in row:
            return row['actual_amount'] <= row.get('budget_amount', 0)
        return row.get('ytd_actual', 0) <= row.get('ytd_budget', 0)
    
    agg['is_favorable'] = agg.apply(is_favorable, axis=1)
    
    return agg



def filter_current_month(df: pd.DataFrame, year: int, month: int) -> pd.DataFrame:
    """Filter data for a specific month."""
    if df.empty:
        return df
    return df[(df['year'] == year) & (df['month'] == month)]


def calculate_ytd(df: pd.DataFrame, year: int, through_month: int) -> pd.DataFrame:
    """
    Calculate year-to-date totals through specified month.
    """
    if df.empty:
        return df
        
    # Filter for the year and months up to through_month
    ytd_df = df[(df['year'] == year) & (df['month'] <= through_month)]
    
    # Aggregate by account
    agg = ytd_df.groupby(
        ['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code']
    ).agg({
        'budget_amount': 'sum',
        'actual_amount': 'sum'
    }).reset_index()
    
    # Recalculate variance
    agg['variance'] = agg['budget_amount'] - agg['actual_amount']
    agg['variance_pct'] = agg.apply(
        lambda row: calculate_variance_percent(row['budget_amount'], row['actual_amount']),
        axis=1
    )
    
    def is_favorable(row):
        if row['account_type'] == 'Credit':
            return row['actual_amount'] >= row['budget_amount']
        return row['actual_amount'] <= row['budget_amount']
    
    agg['is_favorable'] = agg.apply(is_favorable, axis=1)
    agg['year'] = year
    agg['month'] = through_month
    
    return agg


def calculate_full_year_comparison(df: pd.DataFrame, year: int, ytd_month: int) -> pd.DataFrame:
    """
    Compare full year budget vs YTD actuals.
    Useful for burn rate analysis.
    """
    if df.empty:
        return df
        
    year_df = df[df['year'] == year]
    
    # Full year budget
    full_year_budget = year_df.groupby(
        ['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code']
    )['budget_amount'].sum().reset_index()
    full_year_budget.rename(columns={'budget_amount': 'full_year_budget'}, inplace=True)
    
    # YTD budget
    ytd_budget = year_df[year_df['month'] <= ytd_month].groupby(
        ['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code']
    )['budget_amount'].sum().reset_index()
    ytd_budget.rename(columns={'budget_amount': 'ytd_budget'}, inplace=True)
    
    # YTD actuals
    ytd_actuals = year_df[year_df['month'] <= ytd_month].groupby(
        ['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code']
    )['actual_amount'].sum().reset_index()
    ytd_actuals.rename(columns={'actual_amount': 'ytd_actual'}, inplace=True)
    
    # Merge all together
    result = full_year_budget.merge(ytd_budget, on=['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code'], how='outer')
    result = result.merge(ytd_actuals, on=['project_code', 'account_category', 'account_subcategory', 'account_type', 'gl_code'], how='outer')
    result = result.fillna(0)
    
    # Calculate variances
    result['ytd_variance'] = result['ytd_budget'] - result['ytd_actual']
    result['ytd_variance_pct'] = result.apply(
        lambda row: calculate_variance_percent(row['ytd_budget'], row['ytd_actual']),
        axis=1
    )
    
    # Burn rate (YTD actual as % of full year budget)
    result['burn_rate'] = result.apply(
        lambda row: (row['ytd_actual'] / row['full_year_budget'] * 100) 
        if row['full_year_budget'] != 0 else 0, axis=1
    )
    
    # Remaining budget
    result['remaining_budget'] = result['full_year_budget'] - result['ytd_actual']
    
    result['year'] = year
    result['through_month'] = ytd_month
    
    return result


def get_trend_data(df: pd.DataFrame, project_code: str = None) -> pd.DataFrame:
    """
    Get monthly trend data for charts.
    """
    if df.empty:
        return df
        
    if project_code:
        df = df[df['project_code'] == project_code]
    
    trend = df.groupby(['year', 'month', 'year_month']).agg({
        'budget_amount': 'sum',
        'actual_amount': 'sum',
        'variance': 'sum'
    }).reset_index()
    
    trend = trend.sort_values(['year', 'month'])
    trend['period'] = trend['year_month'].astype(str)
    
    return trend

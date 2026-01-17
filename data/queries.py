"""
Data access layer for the financial variance analysis dashboard.
Provides SQL queries and data retrieval functions.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "financial_data.db"


def get_connection():
    """Get SQLite database connection."""
    return sqlite3.connect(DB_PATH)


def get_projects() -> pd.DataFrame:
    """Get all projects with their details."""
    query = """
        SELECT project_code, project_title, year
        FROM projects
        ORDER BY year DESC, project_code
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_account_hierarchy() -> pd.DataFrame:
    """Get account categories and subcategories."""
    query = """
        SELECT account_number, account_subcategory, account_type, account_category
        FROM account_categories
        ORDER BY account_category, account_subcategory
    """
    with get_connection() as conn:
        return pd.read_sql_query(query, conn)


def get_budget_data(project_code: str = None, start_date: str = None, end_date: str = None) -> pd.DataFrame:
    """
    Get budget data with optional filters.
    
    Args:
        project_code: Filter by project code (optional)
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
    """
    query = """
        SELECT b.gl_code, b.budget_amount, b.project_code, b.date,
               ac.account_subcategory, ac.account_type, ac.account_category
        FROM budget b
        JOIN account_categories ac ON b.gl_code = ac.account_number
        WHERE 1=1
    """
    params = []
    
    if project_code:
        query += " AND b.project_code = ?"
        params.append(project_code)
    if start_date:
        query += " AND b.date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND b.date <= ?"
        params.append(end_date)
    
    query += " ORDER BY b.date, b.gl_code"
    
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_actuals_data(project_code: str = None, start_date: str = None, end_date: str = None) -> pd.DataFrame:
    """
    Get actuals data with optional filters.
    
    Args:
        project_code: Filter by project code (optional)
        start_date: Start date in YYYY-MM-DD format (optional)
        end_date: End date in YYYY-MM-DD format (optional)
    """
    query = """
        SELECT a.gl_code, a.actual_amount, a.project_code, a.date,
               ac.account_subcategory, ac.account_type, ac.account_category
        FROM actuals a
        JOIN account_categories ac ON a.gl_code = ac.account_number
        WHERE 1=1
    """
    params = []
    
    if project_code:
        query += " AND a.project_code = ?"
        params.append(project_code)
    if start_date:
        query += " AND a.date >= ?"
        params.append(start_date)
    if end_date:
        query += " AND a.date <= ?"
        params.append(end_date)
    
    query += " ORDER BY a.date, a.gl_code"
    
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)


def get_merged_variance_data(project_code: str = None, year: int = None) -> pd.DataFrame:
    """
    Get merged budget and actuals data with variance calculations.
    Groups by month and account category/subcategory.
    
    Args:
        project_code: Filter by project code (optional)
        year: Filter by year (optional)
    """
    budget_df = get_budget_data(project_code)
    actuals_df = get_actuals_data(project_code)
    
    # Add month/year columns
    budget_df['date'] = pd.to_datetime(budget_df['date'])
    actuals_df['date'] = pd.to_datetime(actuals_df['date'])
    
    budget_df['year'] = budget_df['date'].dt.year
    budget_df['month'] = budget_df['date'].dt.month
    budget_df['year_month'] = budget_df['date'].dt.to_period('M')
    
    actuals_df['year'] = actuals_df['date'].dt.year
    actuals_df['month'] = actuals_df['date'].dt.month
    actuals_df['year_month'] = actuals_df['date'].dt.to_period('M')
    
    # Filter by year if specified
    if year:
        budget_df = budget_df[budget_df['year'] == year]
        actuals_df = actuals_df[actuals_df['year'] == year]
    
    # Aggregate budget by month and account
    budget_agg = budget_df.groupby(
        ['project_code', 'year', 'month', 'year_month', 'gl_code', 
         'account_category', 'account_subcategory', 'account_type']
    )['budget_amount'].sum().reset_index()
    
    # Aggregate actuals by month and account
    actuals_agg = actuals_df.groupby(
        ['project_code', 'year', 'month', 'year_month', 'gl_code',
         'account_category', 'account_subcategory', 'account_type']
    )['actual_amount'].sum().reset_index()
    
    # Merge budget and actuals
    merged = pd.merge(
        budget_agg, actuals_agg,
        on=['project_code', 'year', 'month', 'year_month', 'gl_code',
            'account_category', 'account_subcategory', 'account_type'],
        how='outer'
    ).fillna(0)
    
    # Calculate variance
    merged['variance'] = merged['budget_amount'] - merged['actual_amount']
    merged['variance_pct'] = merged.apply(
        lambda row: (row['variance'] / row['budget_amount'] * 100) 
        if row['budget_amount'] != 0 else 0, axis=1
    )
    
    # Determine favorable/unfavorable
    # For expenses (Debit): under budget is favorable
    # For revenue (Credit): over budget is favorable
    def is_favorable(row):
        if row['account_type'] == 'Credit':  # Revenue
            return row['actual_amount'] >= row['budget_amount']
        else:  # Expense (Debit)
            return row['actual_amount'] <= row['budget_amount']
    
    merged['is_favorable'] = merged.apply(is_favorable, axis=1)
    
    # Convert Period to string for JSON serialization
    if 'year_month' in merged.columns:
        merged['year_month'] = merged['year_month'].astype(str)
    
    return merged.sort_values(['year', 'month', 'account_category', 'account_subcategory'])


def get_available_periods() -> dict:
    """Get available years and months from the data."""
    with get_connection() as conn:
        years_query = "SELECT DISTINCT strftime('%Y', date) as year FROM budget ORDER BY year"
        years = pd.read_sql_query(years_query, conn)['year'].tolist()
        
        months_query = """
            SELECT DISTINCT strftime('%Y', date) as year, strftime('%m', date) as month 
            FROM budget 
            ORDER BY year, month
        """
        months = pd.read_sql_query(months_query, conn)
    
    return {
        'years': [int(y) for y in years],
        'months': months.to_dict('records')
    }

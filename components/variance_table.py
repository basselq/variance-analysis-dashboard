"""
Variance table component with drill-down capability.
"""

from dash import html, dash_table
from dash.dash_table.Format import Format, Scheme, Sign, Symbol
import dash_bootstrap_components as dbc
import pandas as pd


def format_currency(value):
    """Format number as currency."""
    if pd.isna(value):
        return "$0"
    if value >= 0:
        return f"${value:,.0f}"
    return f"-${abs(value):,.0f}"


def format_percentage(value):
    """Format number as percentage."""
    if pd.isna(value):
        return "0.0%"
    return f"{value:+.1f}%"


# Define currency format for DataTable
currency_format = Format(
    symbol=Symbol.yes,
    symbol_prefix='$',
    scheme=Scheme.fixed,
    precision=0,
    group=','
)

currency_format_signed = Format(
    symbol=Symbol.yes,
    symbol_prefix='$',
    scheme=Scheme.fixed,
    precision=0,
    group=',',
    sign=Sign.positive
)

pct_format = Format(
    scheme=Scheme.fixed,
    precision=1,
    sign=Sign.positive
)


def create_variance_table(df, view_mode="month"):
    """
    Create detailed variance table with conditional formatting.
    
    Args:
        df: DataFrame with variance data
        view_mode: 'month', 'ytd', or 'full_year'
    """
    if df.empty:
        return html.Div(
            dbc.Alert("No data available for the selected filters.", color="info"),
            className="p-3"
        )
    
    # Aggregate by category and subcategory
    if view_mode == 'full_year':
        agg_cols = {
            'full_year_budget': 'sum',
            'ytd_budget': 'sum',
            'ytd_actual': 'sum',
            'ytd_variance': 'sum',
            'remaining_budget': 'sum'
        }
        display_cols = [
            {'name': 'Category', 'id': 'account_category'},
            {'name': 'Subcategory', 'id': 'account_subcategory'},
            {'name': 'Full Year Budget', 'id': 'full_year_budget', 'type': 'numeric', 'format': currency_format},
            {'name': 'YTD Budget', 'id': 'ytd_budget', 'type': 'numeric', 'format': currency_format},
            {'name': 'YTD Actual', 'id': 'ytd_actual', 'type': 'numeric', 'format': currency_format},
            {'name': 'YTD Variance', 'id': 'ytd_variance', 'type': 'numeric', 'format': currency_format_signed},
            {'name': 'Remaining Budget', 'id': 'remaining_budget', 'type': 'numeric', 'format': currency_format},
        ]
    else:
        agg_cols = {
            'budget_amount': 'sum',
            'actual_amount': 'sum',
            'variance': 'sum'
        }
        display_cols = [
            {'name': 'Category', 'id': 'account_category'},
            {'name': 'Subcategory', 'id': 'account_subcategory'},
            {'name': 'Budget', 'id': 'budget_amount', 'type': 'numeric', 'format': currency_format},
            {'name': 'Actual', 'id': 'actual_amount', 'type': 'numeric', 'format': currency_format},
            {'name': 'Variance $', 'id': 'variance', 'type': 'numeric', 'format': currency_format_signed},
            {'name': 'Variance %', 'id': 'variance_pct', 'type': 'numeric', 'format': pct_format},
        ]
    
    # Prepare table data
    table_data = df.groupby(['account_category', 'account_subcategory', 'account_type']).agg(agg_cols).reset_index()
    
    # Calculate variance percentage
    if view_mode == 'full_year':
        table_data['variance_pct'] = table_data.apply(
            lambda row: (row['ytd_variance'] / row['ytd_budget'] * 100) if row['ytd_budget'] != 0 else 0,
            axis=1
        )
    else:
        table_data['variance_pct'] = table_data.apply(
            lambda row: (row['variance'] / row['budget_amount'] * 100) if row['budget_amount'] != 0 else 0,
            axis=1
        )
    
    # Determine favorable status
    def is_favorable(row):
        variance_col = 'ytd_variance' if view_mode == 'full_year' else 'variance'
        if row['account_type'] == 'Credit':
            return row[variance_col] <= 0  # Revenue: actual > budget is good
        return row[variance_col] >= 0  # Expense: actual < budget is good
    
    table_data['is_favorable'] = table_data.apply(is_favorable, axis=1)
    
    # Sort for display
    table_data = table_data.sort_values(['account_category', 'account_subcategory'])
    
    # Create conditional styles for variance columns
    variance_col = 'ytd_variance' if view_mode == 'full_year' else 'variance'
    
    style_data_conditional = [
        # Favorable rows (green)
        {
            'if': {
                'filter_query': '{is_favorable} = true',
                'column_id': variance_col
            },
            'backgroundColor': 'rgba(40, 167, 69, 0.15)',
            'color': '#155724',
            'fontWeight': 'bold'
        },
        # Unfavorable rows (red)
        {
            'if': {
                'filter_query': '{is_favorable} = false',
                'column_id': variance_col
            },
            'backgroundColor': 'rgba(220, 53, 69, 0.15)',
            'color': '#721c24',
            'fontWeight': 'bold'
        },
        # Favorable variance %
        {
            'if': {
                'filter_query': '{is_favorable} = true',
                'column_id': 'variance_pct'
            },
            'backgroundColor': 'rgba(40, 167, 69, 0.15)',
            'color': '#155724'
        },
        # Unfavorable variance %
        {
            'if': {
                'filter_query': '{is_favorable} = false',
                'column_id': 'variance_pct'
            },
            'backgroundColor': 'rgba(220, 53, 69, 0.15)',
            'color': '#721c24'
        },
        # Striped rows
        {
            'if': {'row_index': 'odd'},
            'backgroundColor': 'rgba(0, 0, 0, 0.03)'
        }
    ]
    
    # Create the DataTable
    table = dash_table.DataTable(
        id='variance-table',
        columns=display_cols,
        data=table_data.to_dict('records'),
        style_table={'overflowX': 'auto'},
        style_header={
            'backgroundColor': '#343a40',
            'color': 'white',
            'fontWeight': 'bold',
            'textAlign': 'center',
            'padding': '12px'
        },
        style_cell={
            'textAlign': 'left',
            'padding': '10px 15px',
            'fontFamily': '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
            'fontSize': '14px'
        },
        style_cell_conditional=[
            {'if': {'column_type': 'numeric'}, 'textAlign': 'right'}
        ],
        style_data_conditional=style_data_conditional,
        sort_action='native',
        filter_action='native',
        page_size=15,
        export_format='xlsx'
    )
    
    return dbc.Card([
        dbc.CardHeader([
            html.H5("Detailed Variance Analysis", className="mb-0 d-inline"),
            html.Span(" 📊", className="ms-2")
        ]),
        dbc.CardBody(table, className="p-0")
    ], className="shadow-sm")


def create_summary_row(df, view_mode="month"):
    """Create summary statistics row."""
    if df.empty:
        return html.Div()
    
    if view_mode == 'full_year':
        total_fy_budget = df['full_year_budget'].sum()
        total_ytd_budget = df['ytd_budget'].sum()
        total_ytd_actual = df['ytd_actual'].sum()
        total_variance = df['ytd_variance'].sum()
        
        return dbc.Row([
            dbc.Col([
                html.Strong("Summary: "),
                html.Span(f"Full Year Budget: {format_currency(total_fy_budget)} | "),
                html.Span(f"YTD Budget: {format_currency(total_ytd_budget)} | "),
                html.Span(f"YTD Actual: {format_currency(total_ytd_actual)} | "),
                html.Span(f"Variance: ", className="fw-bold"),
                html.Span(
                    format_currency(total_variance),
                    className="text-success fw-bold" if total_variance >= 0 else "text-danger fw-bold"
                )
            ])
        ], className="mt-3 p-2 bg-light rounded")
    else:
        total_budget = df['budget_amount'].sum()
        total_actual = df['actual_amount'].sum()
        total_variance = df['variance'].sum()
        variance_pct = (total_variance / total_budget * 100) if total_budget != 0 else 0
        
        return dbc.Row([
            dbc.Col([
                html.Strong("Summary: "),
                html.Span(f"Budget: {format_currency(total_budget)} | "),
                html.Span(f"Actual: {format_currency(total_actual)} | "),
                html.Span(f"Variance: ", className="fw-bold"),
                html.Span(
                    f"{format_currency(total_variance)} ({format_percentage(variance_pct)})",
                    className="text-success fw-bold" if total_variance >= 0 else "text-danger fw-bold"
                )
            ])
        ], className="mt-3 p-2 bg-light rounded")

"""
Financial Variance Analysis Dashboard
=====================================
A PowerBI-like dashboard for analyzing budget vs actual variances.

Run with: python app.py
Access at: http://127.0.0.1:8050
"""

from dash import Dash, html, dcc, callback, Output, Input, State
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime

# Import our modules
from data.queries import (
    get_projects, 
    get_account_hierarchy, 
    get_merged_variance_data,
    get_available_periods
)
from calculations.variance import (
    filter_current_month,
    calculate_ytd,
    calculate_full_year_comparison,
    get_trend_data,
    aggregate_by_category,
    aggregate_by_subcategory
)
from components.filters import create_filters_row
from components.kpi_cards import create_kpi_row, create_full_year_kpi_row
from components.charts import (
    create_variance_bar_chart,
    create_trend_chart,
    create_waterfall_chart,
    create_subcategory_donut
)
from components.variance_table import create_variance_table, create_summary_row


# Initialize the app with Bootstrap theme
app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)
app.title = "Variance Analysis Dashboard"

# Load initial data
projects = get_projects()
account_hierarchy = get_account_hierarchy()
periods = get_available_periods()
categories = account_hierarchy['account_category'].unique().tolist()

# Get current period defaults
current_year = datetime.now().year
current_month = datetime.now().month

# If current year not in data, use latest available
if current_year not in periods['years']:
    current_year = max(periods['years']) if periods['years'] else 2024


# ============================================================================
# LAYOUT
# ============================================================================

app.layout = dbc.Container([
    # Header
    html.Div([
        dbc.Row([
            dbc.Col([
                html.H1("📊 Variance Analysis Dashboard", className="mb-0"),
                html.P("Budget vs Actual Financial Analysis", className="subtitle mb-0 mt-1 opacity-75")
            ], md=8),
            dbc.Col([
                html.Div([
                    html.Small("Last Updated", className="d-block text-light opacity-75"),
                    html.Span(datetime.now().strftime("%B %d, %Y"), className="fw-bold")
                ], className="text-end")
            ], md=4, className="d-flex align-items-center justify-content-end")
        ])
    ], className="dashboard-header"),
    
    # Filters Row
    create_filters_row(
        projects=projects,
        years=periods['years'],
        categories=categories,
        current_year=current_year,
        current_month=current_month
    ),
    
    # KPI Cards Container
    html.Div(id="kpi-container"),
    
    # Charts Row
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Loading(
                        dcc.Graph(id="variance-bar-chart", config={"displayModeBar": False}),
                        type="circle"
                    )
                ])
            ], className="shadow-sm h-100")
        ], md=6, className="mb-4"),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Loading(
                        dcc.Graph(id="trend-chart", config={"displayModeBar": False}),
                        type="circle"
                    )
                ])
            ], className="shadow-sm h-100")
        ], md=6, className="mb-4"),
    ]),
    
    # Secondary Charts Row
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Loading(
                        dcc.Graph(id="waterfall-chart", config={"displayModeBar": False}),
                        type="circle"
                    )
                ])
            ], className="shadow-sm h-100")
        ], md=7, className="mb-4"),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    dcc.Loading(
                        dcc.Graph(id="donut-chart", config={"displayModeBar": False}),
                        type="circle"
                    )
                ])
            ], className="shadow-sm h-100")
        ], md=5, className="mb-4"),
    ]),
    
    # Variance Table
    html.Div(id="variance-table-container", className="mb-4"),
    
    # Summary Row
    html.Div(id="summary-container"),
    
    # Footer
    html.Div([
        html.Hr(),
        html.P([
            "Variance Analysis Dashboard | ",
            html.Span("Favorable", className="text-success fw-bold"), " = Under Budget (Expenses) or Over Budget (Revenue) | ",
            html.Span("Unfavorable", className="text-danger fw-bold"), " = Over Budget (Expenses) or Under Budget (Revenue)"
        ])
    ], className="dashboard-footer"),
    
    # Store for processed data
    dcc.Store(id="processed-data-store")
    
], fluid=True, className="py-3")


# ============================================================================
# CALLBACKS
# ============================================================================

@callback(
    Output("processed-data-store", "data"),
    Input("view-mode-toggle", "value"),
    Input("project-selector", "value"),
    Input("year-selector", "value"),
    Input("month-selector", "value"),
    Input("category-filter", "value")
)
def process_data(view_mode, project, year, month, category):
    """Process and filter data based on user selections."""
    
    # Get base data
    project_filter = None if project == "all" else project
    raw_data = get_merged_variance_data(project_code=project_filter, year=year)
    
    if raw_data.empty:
        return {"empty": True}
    
    # Apply category filter
    if category != "all":
        raw_data = raw_data[raw_data['account_category'] == category]
    
    # Process based on view mode
    if view_mode == "month":
        processed = filter_current_month(raw_data, year, month)
    elif view_mode == "ytd":
        processed = calculate_ytd(raw_data, year, month)
    else:  # full_year
        processed = calculate_full_year_comparison(raw_data, year, month)
    
    if processed.empty:
        return {"empty": True, "view_mode": view_mode}
    
    return {
        "empty": False,
        "view_mode": view_mode,
        "data": processed.to_dict('records'),
        "year": year,
        "month": month
    }


@callback(
    Output("kpi-container", "children"),
    Input("processed-data-store", "data")
)
def update_kpi_cards(store_data):
    """Update KPI cards based on processed data."""
    
    if not store_data or store_data.get("empty"):
        return dbc.Alert("No data available for the selected filters.", color="warning")
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    if view_mode == "full_year":
        total_fy_budget = df['full_year_budget'].sum()
        total_ytd_budget = df['ytd_budget'].sum()
        total_ytd_actual = df['ytd_actual'].sum()
        total_variance = df['ytd_variance'].sum()
        burn_rate = (total_ytd_actual / total_fy_budget * 100) if total_fy_budget != 0 else 0
        
        return create_full_year_kpi_row(
            full_year_budget=total_fy_budget,
            ytd_budget=total_ytd_budget,
            ytd_actual=total_ytd_actual,
            ytd_variance=total_variance,
            burn_rate=burn_rate
        )
    else:
        total_budget = df['budget_amount'].sum()
        total_actual = df['actual_amount'].sum()
        total_variance = df['variance'].sum()
        variance_pct = (total_variance / total_budget * 100) if total_budget != 0 else 0
        
        # Determine if overall is favorable (simplified: positive variance is favorable for net)
        is_favorable = total_variance >= 0
        
        return create_kpi_row(
            total_budget=total_budget,
            total_actual=total_actual,
            total_variance=total_variance,
            variance_pct=variance_pct,
            is_favorable=is_favorable
        )


@callback(
    Output("variance-bar-chart", "figure"),
    Input("processed-data-store", "data")
)
def update_variance_bar_chart(store_data):
    """Update variance by category bar chart."""
    
    if not store_data or store_data.get("empty"):
        return create_variance_bar_chart(pd.DataFrame())
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    if view_mode == "full_year":
        # Use ytd_variance for full year view
        df['variance'] = df['ytd_variance']
    
    cat_data = aggregate_by_category(df)
    
    title = "Variance by Category"
    if view_mode == "ytd":
        title = "YTD Variance by Category"
    elif view_mode == "full_year":
        title = "YTD Variance vs Full Year Budget"
    
    return create_variance_bar_chart(cat_data, title=title)


@callback(
    Output("trend-chart", "figure"),
    Input("project-selector", "value"),
    Input("year-selector", "value"),
    Input("category-filter", "value")
)
def update_trend_chart(project, year, category):
    """Update trend line chart."""
    
    project_filter = None if project == "all" else project
    raw_data = get_merged_variance_data(project_code=project_filter, year=year)
    
    if raw_data.empty:
        return create_trend_chart(pd.DataFrame())
    
    if category != "all":
        raw_data = raw_data[raw_data['account_category'] == category]
    
    trend_data = get_trend_data(raw_data, project_filter)
    
    return create_trend_chart(trend_data, title=f"Budget vs Actual Trend - {year}")


@callback(
    Output("waterfall-chart", "figure"),
    Input("processed-data-store", "data")
)
def update_waterfall_chart(store_data):
    """Update waterfall chart."""
    
    if not store_data or store_data.get("empty"):
        return create_waterfall_chart(pd.DataFrame())
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    if view_mode == "full_year":
        df['variance'] = df['ytd_variance']
    
    cat_data = aggregate_by_category(df)
    
    title = "Variance Contribution"
    if view_mode == "ytd":
        title = "YTD Variance Contribution"
    
    return create_waterfall_chart(cat_data, title=title)


@callback(
    Output("donut-chart", "figure"),
    Input("processed-data-store", "data")
)
def update_donut_chart(store_data):
    """Update subcategory donut chart."""
    
    if not store_data or store_data.get("empty"):
        return create_subcategory_donut(pd.DataFrame())
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    if view_mode == "full_year":
        df['variance'] = df['ytd_variance']
    
    subcat_data = aggregate_by_subcategory(df)
    
    return create_subcategory_donut(subcat_data.head(8), title="Top Variances by Subcategory")


@callback(
    Output("variance-table-container", "children"),
    Input("processed-data-store", "data")
)
def update_variance_table(store_data):
    """Update detailed variance table."""
    
    if not store_data or store_data.get("empty"):
        return dbc.Alert("No data available for the selected filters.", color="info")
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    return create_variance_table(df, view_mode=view_mode)


@callback(
    Output("summary-container", "children"),
    Input("processed-data-store", "data")
)
def update_summary(store_data):
    """Update summary row."""
    
    if not store_data or store_data.get("empty"):
        return html.Div()
    
    df = pd.DataFrame(store_data["data"])
    view_mode = store_data["view_mode"]
    
    return create_summary_row(df, view_mode=view_mode)


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 VARIANCE ANALYSIS DASHBOARD")
    print("="*60)
    print(f"📊 Dashboard URL: http://127.0.0.1:8050")
    print(f"📁 Database: financial_data.db")
    print(f"📅 Projects loaded: {len(projects)}")
    print(f"📈 Year range: {min(periods['years'])} - {max(periods['years'])}")
    print("="*60 + "\n")
    
    app.run(debug=True, host="127.0.0.1", port=8050)

"""
Filter components for the variance analysis dashboard.
"""

from dash import dcc, html
import dash_bootstrap_components as dbc


def create_view_mode_toggle():
    """Create toggle for switching between Current Month, YTD, and Full Year vs YTD views."""
    return dbc.Card([
        dbc.CardHeader("View Mode", className="fw-bold"),
        dbc.CardBody([
            dbc.RadioItems(
                id="view-mode-toggle",
                options=[
                    {"label": "📅 Current Month", "value": "month"},
                    {"label": "📊 Year-to-Date (YTD)", "value": "ytd"},
                    {"label": "📈 Full Year vs YTD", "value": "full_year"},
                ],
                value="month",
                inline=False,
                className="mb-0"
            )
        ])
    ], className="h-100 shadow-sm")


def create_project_selector(projects):
    """Create dropdown for project selection."""
    options = [{"label": "All Projects", "value": "all"}]
    options.extend([
        {"label": f"{p['project_title']} ({p['project_code']})", "value": p['project_code']}
        for _, p in projects.iterrows()
    ])
    
    return dbc.Card([
        dbc.CardHeader("Project", className="fw-bold"),
        dbc.CardBody([
            dcc.Dropdown(
                id="project-selector",
                options=options,
                value="all",
                clearable=False,
                className="mb-0"
            )
        ])
    ], className="h-100 shadow-sm")


def create_period_selector(years, current_year, current_month):
    """Create year and month selectors."""
    month_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    
    return dbc.Card([
        dbc.CardHeader("Period", className="fw-bold"),
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    dbc.Label("Year", className="small text-muted"),
                    dcc.Dropdown(
                        id="year-selector",
                        options=[{"label": str(y), "value": y} for y in years],
                        value=current_year,
                        clearable=False
                    )
                ], width=6),
                dbc.Col([
                    dbc.Label("Month", className="small text-muted"),
                    dcc.Dropdown(
                        id="month-selector",
                        options=[{"label": month_names[i], "value": i+1} for i in range(12)],
                        value=current_month,
                        clearable=False
                    )
                ], width=6)
            ])
        ])
    ], className="h-100 shadow-sm")


def create_category_filter(categories):
    """Create category filter dropdown."""
    options = [{"label": "All Categories", "value": "all"}]
    options.extend([
        {"label": cat, "value": cat} for cat in categories
    ])
    
    return dbc.Card([
        dbc.CardHeader("Category Filter", className="fw-bold"),
        dbc.CardBody([
            dcc.Dropdown(
                id="category-filter",
                options=options,
                value="all",
                clearable=False,
                className="mb-0"
            )
        ])
    ], className="h-100 shadow-sm")


def create_filters_row(projects, years, categories, current_year=2026, current_month=1):
    """Create the complete filters row."""
    return dbc.Row([
        dbc.Col(create_view_mode_toggle(), md=3),
        dbc.Col(create_project_selector(projects), md=3),
        dbc.Col(create_period_selector(years, current_year, current_month), md=4),
        dbc.Col(create_category_filter(categories), md=2),
    ], className="mb-4 g-3 filters-row")

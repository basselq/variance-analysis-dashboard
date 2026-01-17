"""
KPI card components for summary metrics.
"""

from dash import html
import dash_bootstrap_components as dbc


def format_currency(value):
    """Format number as currency."""
    if value >= 0:
        return f"${value:,.0f}"
    return f"-${abs(value):,.0f}"


def format_percentage(value):
    """Format number as percentage."""
    return f"{value:+.1f}%"


def create_kpi_card(title, value, subtitle=None, is_favorable=None, icon=None):
    """
    Create a single KPI card.
    
    Args:
        title: Card title
        value: Main value to display
        subtitle: Optional subtitle
        is_favorable: True for green, False for red, None for neutral
        icon: Optional icon character
    """
    # Determine color based on favorable status
    if is_favorable is True:
        value_color = "text-success"
        border_color = "border-success"
        status_icon = "✓"
    elif is_favorable is False:
        value_color = "text-danger"
        border_color = "border-danger"
        status_icon = "✗"
    else:
        value_color = "text-primary"
        border_color = "border-primary"
        status_icon = ""
    
    return dbc.Card([
        dbc.CardBody([
            html.Div([
                html.Span(icon or "📊", className="fs-4 me-2"),
                html.Span(title, className="text-muted small text-uppercase fw-bold")
            ], className="d-flex align-items-center mb-2"),
            html.H3([
                html.Span(value, className=value_color),
                html.Span(f" {status_icon}", className=value_color) if status_icon else None
            ], className="mb-1 fw-bold"),
            html.Small(subtitle, className="text-muted") if subtitle else None
        ], className="py-3")
    ], className=f"shadow-sm border-start border-4 {border_color}")


def create_kpi_row(total_budget, total_actual, total_variance, variance_pct, is_favorable):
    """Create a row of KPI cards for summary metrics."""
    return dbc.Row([
        dbc.Col(
            create_kpi_card(
                "Total Budget",
                format_currency(total_budget),
                icon="💰"
            ), 
            md=3
        ),
        dbc.Col(
            create_kpi_card(
                "Total Actual",
                format_currency(total_actual),
                icon="💵"
            ), 
            md=3
        ),
        dbc.Col(
            create_kpi_card(
                "Variance",
                format_currency(total_variance),
                subtitle="Budget - Actual",
                is_favorable=is_favorable,
                icon="📉" if not is_favorable else "📈"
            ), 
            md=3
        ),
        dbc.Col(
            create_kpi_card(
                "Variance %",
                format_percentage(variance_pct),
                is_favorable=is_favorable,
                icon="📊"
            ), 
            md=3
        ),
    ], className="mb-4 g-3")


def create_full_year_kpi_row(full_year_budget, ytd_budget, ytd_actual, ytd_variance, burn_rate):
    """Create KPI row for Full Year vs YTD view."""
    return dbc.Row([
        dbc.Col(
            create_kpi_card(
                "Full Year Budget",
                format_currency(full_year_budget),
                icon="🎯"
            ), 
            md=2
        ),
        dbc.Col(
            create_kpi_card(
                "YTD Budget",
                format_currency(ytd_budget),
                icon="📋"
            ), 
            md=2
        ),
        dbc.Col(
            create_kpi_card(
                "YTD Actual",
                format_currency(ytd_actual),
                icon="💵"
            ), 
            md=2
        ),
        dbc.Col(
            create_kpi_card(
                "YTD Variance",
                format_currency(ytd_variance),
                is_favorable=ytd_variance >= 0,
                icon="📊"
            ), 
            md=3
        ),
        dbc.Col(
            create_kpi_card(
                "Burn Rate",
                f"{burn_rate:.1f}%",
                subtitle="YTD Actual / Full Year Budget",
                icon="🔥"
            ), 
            md=3
        ),
    ], className="mb-4 g-3")

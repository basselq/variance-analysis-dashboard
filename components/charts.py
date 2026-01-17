"""
Chart components for variance visualization.
"""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


def create_variance_bar_chart(df, title="Variance by Category"):
    """
    Create a horizontal bar chart showing variance by category.
    """
    if df.empty:
        return go.Figure().update_layout(
            title=title,
            annotations=[{"text": "No data available", "showarrow": False}]
        )
    
    # Sort by absolute variance
    df_sorted = df.sort_values('variance', key=abs, ascending=True)
    
    # Create color based on favorable status
    colors = ['#28a745' if fav else '#dc3545' for fav in df_sorted['is_favorable']]
    
    fig = go.Figure(go.Bar(
        x=df_sorted['variance'],
        y=df_sorted['account_category'],
        orientation='h',
        marker_color=colors,
        text=[f"${v:,.0f}" for v in df_sorted['variance']],
        textposition='outside',
        hovertemplate=(
            "<b>%{y}</b><br>" +
            "Variance: $%{x:,.2f}<br>" +
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        xaxis_title="Variance ($)",
        yaxis_title="",
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(gridcolor='rgba(128,128,128,0.2)', zeroline=True, zerolinecolor='rgba(128,128,128,0.5)')
    )
    
    return fig


def create_trend_chart(df, title="Budget vs Actual Trend"):
    """
    Create line chart showing budget vs actual over time.
    """
    if df.empty:
        return go.Figure().update_layout(
            title=title,
            annotations=[{"text": "No data available", "showarrow": False}]
        )
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['period'],
        y=df['budget_amount'],
        mode='lines+markers',
        name='Budget',
        line=dict(color='#007bff', width=2),
        marker=dict(size=8)
    ))
    
    fig.add_trace(go.Scatter(
        x=df['period'],
        y=df['actual_amount'],
        mode='lines+markers',
        name='Actual',
        line=dict(color='#28a745', width=2),
        marker=dict(size=8)
    ))
    
    # Add variance as area
    fig.add_trace(go.Scatter(
        x=df['period'],
        y=df['variance'],
        mode='lines',
        name='Variance',
        line=dict(color='#ffc107', width=1, dash='dot'),
        fill='tozeroy',
        fillcolor='rgba(255, 193, 7, 0.2)'
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        xaxis_title="Period",
        yaxis_title="Amount ($)",
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(gridcolor='rgba(128,128,128,0.2)'),
        yaxis=dict(gridcolor='rgba(128,128,128,0.2)')
    )
    
    return fig


def create_waterfall_chart(df, title="Variance Waterfall"):
    """
    Create waterfall chart showing contribution to total variance.
    """
    if df.empty:
        return go.Figure().update_layout(
            title=title,
            annotations=[{"text": "No data available", "showarrow": False}]
        )
    
    # Sort categories for waterfall
    categories = df['account_category'].tolist()
    values = df['variance'].tolist()
    
    # Add total
    categories.append("Net Variance")
    
    fig = go.Figure(go.Waterfall(
        orientation='v',
        measure=['relative'] * len(df) + ['total'],
        x=categories,
        y=values + [sum(values)],
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        decreasing={"marker": {"color": "#dc3545"}},
        increasing={"marker": {"color": "#28a745"}},
        totals={"marker": {"color": "#007bff"}},
        textposition="outside",
        text=[f"${v:+,.0f}" for v in values] + [f"${sum(values):+,.0f}"]
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        height=350,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        yaxis=dict(gridcolor='rgba(128,128,128,0.2)')
    )
    
    return fig


def create_subcategory_donut(df, title="Variance by Subcategory"):
    """
    Create donut chart showing variance distribution by subcategory.
    """
    if df.empty:
        return go.Figure().update_layout(
            title=title,
            annotations=[{"text": "No data available", "showarrow": False}]
        )
    
    # Use absolute variance for sizing
    df_plot = df.copy()
    df_plot['abs_variance'] = df_plot['variance'].abs()
    
    colors = ['#28a745' if fav else '#dc3545' for fav in df_plot['is_favorable']]
    
    fig = go.Figure(go.Pie(
        labels=df_plot['account_subcategory'],
        values=df_plot['abs_variance'],
        hole=0.5,
        marker_colors=colors,
        textinfo='label+percent',
        hovertemplate=(
            "<b>%{label}</b><br>" +
            "Variance: $%{value:,.2f}<br>" +
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    
    return fig


def create_project_comparison_chart(df, title="Variance by Project"):
    """
    Create grouped bar chart comparing projects.
    """
    if df.empty:
        return go.Figure().update_layout(
            title=title,
            annotations=[{"text": "No data available", "showarrow": False}]
        )
    
    project_summary = df.groupby('project_code').agg({
        'budget_amount': 'sum',
        'actual_amount': 'sum',
        'variance': 'sum'
    }).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Budget',
        x=project_summary['project_code'],
        y=project_summary['budget_amount'],
        marker_color='#007bff'
    ))
    
    fig.add_trace(go.Bar(
        name='Actual',
        x=project_summary['project_code'],
        y=project_summary['actual_amount'],
        marker_color='#28a745'
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=16)),
        barmode='group',
        height=300,
        margin=dict(l=20, r=20, t=50, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(gridcolor='rgba(128,128,128,0.2)'),
        yaxis=dict(gridcolor='rgba(128,128,128,0.2)')
    )
    
    return fig

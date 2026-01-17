# Variance Analysis Dashboard - Walkthrough

## Overview

A **PowerBI-like financial dashboard** built with Python and Plotly Dash for analyzing budget vs actual variances at project, category, and subcategory levels.

![Dashboard in Full Year vs YTD mode with KPI cards, variance chart, and filter controls](/home/bassel/.gemini/antigravity/brain/d45bf956-7857-4ca9-b7f7-e607fa9c8a1e/full_year_ytd_working_1768617202062.png)

---

## Key Features

### 1. Three View Modes
| Mode | Description |
|------|-------------|
| **Current Month** | Variance for a single selected month |
| **Year-to-Date** | Cumulative variance from January through selected month |
| **Full Year vs YTD** | Full year budget alongside YTD actuals for burn rate analysis |

### 2. Interactive Filters
- **Project Selector**: Filter by specific project or view all
- **Year/Month Selectors**: Choose analysis period
- **Category Filter**: Filter by account category

### 3. Key Metrics (KPI Cards)
- Total Budget / Full Year Budget
- Total Actual / YTD Actual
- Variance ($ and %)
- Burn Rate (in Full Year mode)

### 4. Visualizations
- **Variance Bar Chart**: Category-level variance comparison
- **Trend Chart**: Budget vs Actual over time
- **Waterfall Chart**: Variance contribution breakdown
- **Donut Chart**: Top variances by subcategory

### 5. Detailed Variance Table
- Drill-down from Category → Subcategory
- Conditional formatting (green=favorable, red=unfavorable)
- Sortable and filterable columns
- Export to Excel

---

## Project Structure

```
/home/bassel/dashboard/
├── app.py                  # Main dashboard application
├── requirements.txt        # Python dependencies
├── financial_data.db       # SQLite database
├── data/
│   └── queries.py          # Data access layer
├── calculations/
│   └── variance.py         # Variance calculation engine
├── components/
│   ├── filters.py          # Filter components
│   ├── kpi_cards.py        # Summary KPI cards
│   ├── charts.py           # Visualization components
│   └── variance_table.py   # Detailed variance table
└── assets/
    └── styles.css          # Custom styling
```

---

## Running the Dashboard

```bash
cd /home/bassel/dashboard
pip install -r requirements.txt
python app.py
```

Access at: **http://127.0.0.1:8050**

---

## Testing Results

| Test | Status |
|------|--------|
| Dashboard loads without errors | ✅ Pass |
| View mode toggle works | ✅ Pass |
| Project filter works | ✅ Pass |
| Year/Month selectors work | ✅ Pass |
| KPI cards display data | ✅ Pass |
| Charts render correctly | ✅ Pass |
| Variance table displays | ✅ Pass |
| Format specifiers fixed | ✅ Pass |
| Period serialization fixed | ✅ Pass |

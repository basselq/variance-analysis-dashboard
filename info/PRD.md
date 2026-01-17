# Financial Variance Analysis Dashboard - PRD

## Executive Summary

Build an interactive financial dashboard using **Python + Plotly Dash** that enables financial analysts to perform comprehensive variance analysis (Budget vs Actual) with drill-down capabilities across projects, time periods, and account categories.

---

## Data Foundation

### Database Schema

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `account_categories` | Account hierarchy | account_number (PK), account_subcategory, account_type, account_category |
| `projects` | Project definitions | project_code (PK), year, project_title |
| `budget` | Budget amounts | gl_code, budget_amount, project_code, date |
| `actuals` | Actual spending | gl_code, actual_amount, project_code, date |

### Data Characteristics
- **Date Range**: January 2024 - June 2026
- **Projects**: PRJ-24-OPS, PRJ-25-EXP, PRJ-26-ADM
- **Account Categories**: Revenue, Direct Labor, Sales Expenses, Administrative Expenses
- **Account Subcategories**: Service Revenue, Salaries, Advertisement, Depreciation, Electricity, Supplies

---

## Dashboard Requirements

### Core Variance Analysis Views

1. **Current Month**: Variance for a single selected month
2. **Year-to-Date (YTD)**: Cumulative variance from January to selected month
3. **Full Year vs YTD**: Full year budget alongside YTD actuals for burn rate analysis

### Key Questions Dashboard Must Answer

1. **Current Month Analysis**
   - What is the variance for each account category this month?
   - Which projects are over/under budget this month?

2. **Year-to-Date (YTD) Analysis**
   - How are we tracking against YTD budget?
   - Which categories show concerning trends?

3. **Full Year Projection**
   - Full year budget vs YTD actuals
   - Burn rate analysis

---

## Technical Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.10+ |
| Dashboard Framework | Plotly Dash |
| UI Components | Dash Bootstrap Components |
| Data Processing | Pandas |
| Database | SQLite |
| Charts | Plotly Express |

---

## Favorable/Unfavorable Logic

- **Revenue** accounts (Credit type): Actual > Budget = Favorable ✓
- **Expense** accounts (Debit type): Actual < Budget = Favorable ✓

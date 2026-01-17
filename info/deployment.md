# Deployment Plan

## Hosting Strategy

Since this is a Python web application (Plotly Dash), it **cannot be hosted on GitHub Pages**, which only supports static sites (HTML/CSS/JS).

**Recommendation:**
1.  **Source Code**: Host on **GitHub**.
2.  **Live App**: Deploy on **Render** (Free Tier available) or **PythonAnywhere**.

---

## Step 1: Push to GitHub

1.  Create a new repository on GitHub (e.g., `variance-analysis-dashboard`).
2.  Push your local code:
    ```bash
    git remote add origin https://github.com/your-username/variance-analysis-dashboard.git
    git push -u origin main
    ```

## Step 2: Prepare for Deployment (Render)

Render detects Python apps automatically if `requirements.txt` and a web server entry point exists.

### 1. Verification
Ensure `requirements.txt` includes:
- `gunicorn` (Production web server)
- `dash`
- `pandas`
- `dash-bootstrap-components`

Add `gunicorn` if missing:
```bash
pip install gunicorn
pip freeze > requirements.txt
```

### 2. Create `Procfile` (Optional but recommended)
Create a file named `Procfile` in the root directory:
```
web: gunicorn app:server
```
*(Note: standard `app:server` syntax assumes your Dash app exposes `server = app.server`)*

**Action Needed in `app.py`**:
Ensure you expose the underlying Flask server:
```python
app = Dash(...)
server = app.server  # Add this line
```

## Step 3: Deploy to Render

1.  Sign up at [render.com](https://render.com).
2.  Click **New +** → **Web Service**.
3.  Connect your GitHub repository.
4.  Settings:
    -   **Environment**: Python 3
    -   **Build Command**: `pip install -r requirements.txt`
    -   **Start Command**: `gunicorn app:server`
5.  Click **Create Web Service**.

---

## Alternative: PythonAnywhere

1.  Sign up for a free account.
2.  Upload code or pull from GitHub console.
3.  Configure WSGI file to point to your Flask app (`server`).

---

## Publishing Checklist
- [ ] `server = app.server` exposed in `app.py`
- [ ] `gunicorn` added to `requirements.txt`
- [ ] `Procfile` created
- [ ] Pushed to GitHub
- [ ] Linked to Deployment Service

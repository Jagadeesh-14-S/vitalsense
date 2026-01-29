# VITALSENSE-X

Health Risk Prediction demo app built with Streamlit.

## What this repo contains
- `app.py` - Streamlit application
- `create_demo_pickles.py` - script to generate demo pickles (`health_risk_model.pkl`, `scaler.pkl`)
- `health_risk_model.pkl`, `scaler.pkl` - demo model & scaler used when real pickles are not provided

## Deploy to Streamlit Community Cloud (recommended)
1. Create a GitHub repository and push the files in this workspace to it.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **New app**, select the repository, branch (usually `main`), and the file `app.py`.
4. Click **Deploy**. Streamlit will install packages from `requirements.txt` and launch the app.

Notes:
- Replace the demo pickles with your trained `health_risk_model.pkl` and `scaler.pkl` to use a real model.
- Keep the repo public for easy sharing, or use a private repo and set the app visibility accordingly in Streamlit Cloud.

## Quick local run
1. (Optional) Create a virtual environment and activate it:

```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# Windows cmd
.\.venv\Scripts\activate.bat
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
streamlit run app.py
```

## Admin access & persistence
- Set an admin password using **Streamlit Secrets** (recommended) or an environment variable locally:
  - In Streamlit Cloud: go to **Settings → Secrets** and add `ADMIN_PASSWORD`.
  - Locally: set `ADMIN_PASSWORD` in your shell before running the app.
- The app logs predictions to a SQLite database file `predictions.db` by default. You can download recent predictions from the admin sidebar.
- For long-term persistence, configure an external database or storage. You can set the `PREDICTIONS_DB` environment variable to point to a different SQLite file path.

If you'd like, I can add PostgreSQL/SQLAlchemy support for a production-grade external DB and a backup/export script. Let me know and I'll implement it.

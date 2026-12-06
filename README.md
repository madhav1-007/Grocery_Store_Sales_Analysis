# Grocery Store Sales Analysis

Flask-based grocery sales analytics dashboard using SQLite and Chart.js.

## Deploy on Render

This repository includes the original raw dataset. During the Render build, the
application cleans the dataset and creates the SQLite database automatically.

Render configuration is provided in `render.yaml`.

- Build command: `pip install -r requirements.txt && python src/preprocessing/clean_data.py && python src/database/create_database.py`
- Start command: `gunicorn backend.app:app`

The generated SQLite database and cleaned CSV are intentionally excluded from
Git because they are recreated during deployment.

# 2D Truss Analysis — Web version

This folder contains the original Python project plus a Streamlit browser interface.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `python -m pip install -r requirements.txt`
4. Run: `python -m streamlit run app.py`

## Deploy
Push this folder to a GitHub repository, then create a Streamlit Community Cloud app:
- Repository: your GitHub repository
- Branch: main
- Main file path: `app.py`

The original Tkinter desktop interface remains in `gui.py`. The browser interface is `app.py`.

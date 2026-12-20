# 2D Truss Analysis & Visualization — Streamlit Edition

A browser-based version of the 2D truss project. It accepts node coordinates, member connections, material properties, nodal loads, and pin/roller support locations, then calculates member axial forces, nodal displacements, and support reactions using a linear-elastic direct-stiffness solver.

## Run locally

```bash
py -m pip install -r requirements.txt
py -m streamlit run streamlit_app.py
```

## Deploy on Streamlit Community Cloud

1. Upload the contents of this folder to the root of a GitHub repository (or add these files to the existing `2D-Truss-Analysis` repository).
2. In Streamlit Community Cloud, choose **Deploy an app** and select the repository and `main` branch.
3. Set **Main file path** to `streamlit_app.py` (not `app.py`, `gui.py`, or `main.py`).
4. Deploy. Streamlit installs packages from `requirements.txt`.

## Input format

Nodes: one `x, y` pair per line, with node indices starting at 0.

Members: one `start_node, end_node` pair per line.

Loads are applied at one selected node in X and Y directions. The pin support restrains X and Y; the roller support restrains Y only.

## Engineering note

This is an educational linear-elastic 2D truss analysis tool. It assumes straight, pin-connected members carrying axial force only, constant material properties, and small displacements. Check connectivity, stability, units, and boundary conditions. Do not use the output as the sole basis for real-world structural design or safety decisions.

import numpy as np
import streamlit as st
import matplotlib.pyplot as plt

from modules.truss_solver import analyze_truss

st.set_page_config(page_title="2D Truss Analysis", page_icon="🏗️", layout="wide")

st.title("2D Truss Analysis & Visualization")
st.caption("Define a planar truss, apply nodal loads, and calculate member forces, nodal displacements, and support reactions.")

with st.sidebar:
    st.header("Model inputs")
    st.markdown("**Nodes:** one `x, y` coordinate pair per line; node numbering starts at 0.")
    nodes_text = st.text_area("Node coordinates (m)", "0, 0\n4, 0\n2, 3", height=115)
    st.markdown("**Members:** one `start, end` node-index pair per line.")
    members_text = st.text_area("Member connections", "0, 1\n0, 2\n1, 2", height=115)
    st.divider()
    st.subheader("Material properties")
    youngs_modulus = st.number_input("Young's modulus, E (Pa)", min_value=1.0, value=200_000_000_000.0, step=1_000_000_000.0, format="%.3e")
    area = st.number_input("Cross-sectional area, A (m²)", min_value=1e-12, value=0.001, format="%.6g")
    st.divider()
    st.subheader("Applied load")
    load_node = st.number_input("Loaded node index", min_value=0, value=2, step=1)
    load_x = st.number_input("Horizontal load Fx (N)", value=0.0, step=100.0)
    load_y = st.number_input("Vertical load Fy (N)", value=-10000.0, step=100.0)
    st.divider()
    st.subheader("Support conditions")
    st.caption("Pin support restrains X and Y. Roller support restrains Y only.")
    pin_node = st.number_input("Pin support node", min_value=0, value=0, step=1)
    roller_node = st.number_input("Roller support node", min_value=0, value=1, step=1)
    run = st.button("Run structural analysis", type="primary", use_container_width=True)

st.info("Example shown: a three-node triangular truss with a 10 kN downward load at Node 2. Edit the inputs in the left panel and run the analysis.")

if run:
    try:
        nodes = [tuple(float(v.strip()) for v in line.split(",")) for line in nodes_text.splitlines() if line.strip()]
        members = [tuple(int(v.strip()) for v in line.split(",")) for line in members_text.splitlines() if line.strip()]
        if any(len(p) != 2 for p in nodes):
            raise ValueError("Each node line must contain exactly two values: x, y.")
        if any(len(p) != 2 for p in members):
            raise ValueError("Each member line must contain exactly two node indices: start, end.")
        if not 0 <= int(load_node) < len(nodes):
            raise ValueError("Loaded node index is outside the node list.")
        if not 0 <= int(pin_node) < len(nodes) or not 0 <= int(roller_node) < len(nodes):
            raise ValueError("Support node index is outside the node list.")
        if int(pin_node) == int(roller_node):
            raise ValueError("Choose different nodes for the pin and roller supports.")

        restrained = [2 * int(pin_node), 2 * int(pin_node) + 1, 2 * int(roller_node) + 1]
        loads = {2 * int(load_node): float(load_x), 2 * int(load_node) + 1: float(load_y)}
        displacement, reactions, member_forces = analyze_truss(
            nodes, members, float(youngs_modulus), float(area), loads, restrained
        )

        st.success("Analysis completed.")
        left, right = st.columns([1.15, 1])
        with left:
            st.subheader("Truss visualization")
            fig, ax = plt.subplots(figsize=(8, 5))
            node_array = np.asarray(nodes)
            for idx, (i, j) in enumerate(members):
                x1, y1 = node_array[i]
                x2, y2 = node_array[j]
                force = member_forces[idx]
                ax.plot([x1, x2], [y1, y2], linewidth=2.6)
                ax.text((x1+x2)/2, (y1+y2)/2, f"M{idx}  {force/1000:.2f} kN", fontsize=8,
                        bbox={"facecolor": "white", "alpha": 0.8, "edgecolor": "none"})
            ax.scatter(node_array[:, 0], node_array[:, 1], s=55, zorder=3)
            for idx, (x, y) in enumerate(nodes):
                ax.annotate(f"Node {idx}", (x, y), xytext=(5, 7), textcoords="offset points")
            ax.scatter(*nodes[int(pin_node)], marker="s", s=110, label="Pin support")
            ax.scatter(*nodes[int(roller_node)], marker="^", s=110, label="Roller support")
            if load_x or load_y:
                x, y = nodes[int(load_node)]
                scale = max(np.ptp(node_array[:, 0]), np.ptp(node_array[:, 1]), 1.0) * 0.22
                magnitude = np.hypot(load_x, load_y)
                if magnitude:
                    ax.annotate("", xy=(x, y), xytext=(x-load_x/magnitude*scale, y-load_y/magnitude*scale),
                                arrowprops={"arrowstyle": "->", "lw": 2.2})
                    ax.text(x-load_x/magnitude*scale, y-load_y/magnitude*scale, "Applied load", fontsize=8)
            ax.set_xlabel("X coordinate (m)")
            ax.set_ylabel("Y coordinate (m)")
            ax.set_title("2D Truss Model")
            ax.grid(True, alpha=0.3)
            ax.set_aspect("equal", adjustable="datalim")
            ax.legend(loc="best")
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        with right:
            st.subheader("Member axial forces")
            st.caption("Positive = tension; negative = compression.")
            st.dataframe([{"Member": f"M{i}", "Force (N)": float(f),
                           "Force (kN)": float(f/1000),
                           "Nature": "Tension" if f >= 0 else "Compression"}
                          for i, f in enumerate(member_forces)], use_container_width=True, hide_index=True)
            st.subheader("Nodal displacements")
            st.dataframe([{"Node": i, "Ux (m)": float(displacement[2*i]),
                           "Uy (m)": float(displacement[2*i+1])}
                          for i in range(len(nodes))], use_container_width=True, hide_index=True)
            st.subheader("Support reactions")
            st.dataframe([{"Node": i, "Reaction X (N)": float(reactions[2*i]),
                           "Reaction Y (N)": float(reactions[2*i+1])}
                          for i in range(len(nodes)) if i in (int(pin_node), int(roller_node))],
                         use_container_width=True, hide_index=True)
        st.caption("Model assumptions: linear-elastic 2D truss members, axial deformation only, constant E and A for all members, and the selected pin/roller restraints. Verify the model, units, connectivity, and support conditions before using results for any real structure.")
    except Exception as exc:
        st.error(f"Could not complete analysis: {exc}")
else:
    st.subheader("How to enter the model")
    st.markdown("1. Enter node coordinates, one node per line.\n2. Connect nodes using zero-based indices in the member list.\n3. Set material properties and load components.\n4. Select the pin and roller support nodes.\n5. Click **Run structural analysis** to view the diagram and results.")

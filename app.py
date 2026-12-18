import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

from modules.truss_solver import analyze_truss

st.set_page_config(page_title="2D Truss Analysis", page_icon="🏗️", layout="wide")

st.title("2D Truss Analysis System")
st.caption("Structural analysis using the Direct Stiffness Method")

st.info(
    "Enter node coordinates in metres, member connections using zero-based node "
    "indices, loads using zero-based degrees of freedom, and restrained DOFs."
)

left, right = st.columns(2)

with left:
    st.subheader("1. Material properties")
    E = st.number_input("Young's modulus, E (Pa)", min_value=1.0, value=200e9, format="%.3e")
    A = st.number_input("Cross-sectional area, A (m²)", min_value=1e-12, value=0.001, format="%.6g")

    st.subheader("2. Nodes")
    nodes_text = st.text_area(
        "One node per line: x, y",
        value="0, 0\n4, 0\n2, 3",
        height=115,
        help="Node numbering starts at 0. Example: 0, 0"
    )

    st.subheader("3. Members")
    members_text = st.text_area(
        "One member per line: start_node, end_node",
        value="0, 1\n0, 2\n1, 2",
        height=100,
        help="Use the node indices listed above."
    )

with right:
    st.subheader("4. Applied loads")
    loads_text = st.text_area(
        "One load per line: DOF, force_in_N",
        value="5, -10000",
        height=115,
        help="DOF numbering: node 0 X=0, Y=1; node 1 X=2, Y=3; etc."
    )

    st.subheader("5. Support conditions")
    restrained_text = st.text_input(
        "Restrained DOF indices (comma-separated)",
        value="0, 1, 3",
        help="Example: 0, 1, 3"
    )

    st.markdown(
        "**DOF convention:** Each node has two degrees of freedom: "
        "horizontal (X), then vertical (Y)."
    )

def parse_pairs(raw, label, cast=float):
    rows = []
    for line_no, line in enumerate(raw.strip().splitlines(), start=1):
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 2:
            raise ValueError(f"{label}, line {line_no}: enter exactly two comma-separated values.")
        try:
            rows.append(tuple(cast(p) for p in parts))
        except ValueError:
            raise ValueError(f"{label}, line {line_no}: contains an invalid number.")
    return rows

def parse_int_list(raw, label):
    try:
        return [int(v.strip()) for v in raw.split(",") if v.strip()]
    except ValueError:
        raise ValueError(f"{label}: enter comma-separated whole numbers.")

if st.button("Run truss analysis", type="primary", use_container_width=True):
    try:
        nodes = parse_pairs(nodes_text, "Nodes", float)
        members = parse_pairs(members_text, "Members", int)
        load_rows = parse_pairs(loads_text, "Loads", int)
        restrained_dofs = parse_int_list(restrained_text, "Restrained DOFs")

        if len(nodes) < 2:
            raise ValueError("Enter at least two nodes.")
        if not members:
            raise ValueError("Enter at least one member.")
        if not (E > 0 and A > 0):
            raise ValueError("Young's modulus and area must be greater than zero.")

        loads = {}
        for dof, force in load_rows:
            if dof in loads:
                loads[dof] += force
            else:
                loads[dof] = force

        total_dofs = 2 * len(nodes)
        for start, end in members:
            if start < 0 or end < 0 or start >= len(nodes) or end >= len(nodes):
                raise ValueError("A member refers to a node index that does not exist.")
        for dof in list(loads) + restrained_dofs:
            if dof < 0 or dof >= total_dofs:
                raise ValueError(f"DOF {dof} is outside the valid range 0 to {total_dofs - 1}.")

        displacement, reactions, forces = analyze_truss(
            nodes, members, E, A, loads, restrained_dofs
        )

        st.success("Analysis completed.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Nodes", len(nodes))
        c2.metric("Members", len(members))
        c3.metric("Applied load entries", len(loads))

        st.subheader("Member force results")
        force_rows = []
        for i, force in enumerate(forces):
            force_rows.append({
                "Member": f"M{i+1}",
                "Start node": members[i][0],
                "End node": members[i][1],
                "Force (N)": float(force),
                "Type": "Tension" if force > 0 else ("Compression" if force < 0 else "Zero force")
            })
        st.dataframe(pd.DataFrame(force_rows), use_container_width=True, hide_index=True)

        st.subheader("Support reactions")
        reaction_rows = [
            {"DOF": dof, "Reaction (N)": float(reactions[dof])}
            for dof in restrained_dofs
        ]
        st.dataframe(pd.DataFrame(reaction_rows), use_container_width=True, hide_index=True)

        st.subheader("Nodal displacements")
        displacement_rows = []
        for i in range(len(nodes)):
            displacement_rows.append({
                "Node": i,
                "X displacement (m)": float(displacement[2*i]),
                "Y displacement (m)": float(displacement[2*i+1])
            })
        st.dataframe(pd.DataFrame(displacement_rows), use_container_width=True, hide_index=True)

        st.subheader("Truss visualization")
        fig, ax = plt.subplots(figsize=(9, 5))
        for i, (start, end) in enumerate(members):
            x1, y1 = nodes[start]
            x2, y2 = nodes[end]
            force = forces[i]
            color = "blue" if force >= 0 else "red"
            ax.plot([x1, x2], [y1, y2], color=color, linewidth=3)
            ax.text((x1+x2)/2, (y1+y2)/2,
                    f"M{i+1}: {abs(force):.1f} N\n{'Tension' if force >= 0 else 'Compression'}",
                    fontsize=8, ha="center",
                    bbox=dict(facecolor="white", alpha=0.8))

        for i, (x, y) in enumerate(nodes):
            ax.scatter(x, y, color="black", s=55, zorder=3)
            ax.annotate(f"Node {i}", (x, y), xytext=(5, 6), textcoords="offset points")

        ax.set_title("2D Truss Structure Analysis")
        ax.set_xlabel("X Coordinate (m)")
        ax.set_ylabel("Y Coordinate (m)")
        ax.grid(True)
        ax.axis("equal")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    except (ValueError, np.linalg.LinAlgError, IndexError) as error:
        st.error(f"Could not complete the analysis: {error}")

st.divider()
st.caption("Educational analysis tool. Verify inputs and results before using them for any real structural design.")

"""Linear-elastic 2D truss analysis using the direct stiffness method."""

import numpy as np


def analyze_truss(nodes, members, youngs_modulus, area, loads, restrained_dofs):
    """Return (displacements, reactions, member_forces) for a 2D truss.

    nodes: [(x, y), ...]
    members: [(start_node_index, end_node_index), ...]
    loads: mapping of global degree-of-freedom index to force in N
    restrained_dofs: global degree-of-freedom indices fixed at zero displacement
    Positive member force is tension; negative is compression.
    """
    nodes = np.asarray(nodes, dtype=float)
    if nodes.ndim != 2 or nodes.shape[1] != 2 or len(nodes) < 2:
        raise ValueError("Enter at least two nodes, each with X,Y coordinates.")
    if not np.isfinite(nodes).all():
        raise ValueError("Node coordinates must be finite numbers.")
    if youngs_modulus <= 0 or area <= 0:
        raise ValueError("Young's modulus and cross-sectional area must be positive.")
    if not members:
        raise ValueError("Enter at least one member.")

    n_dof = 2 * len(nodes)
    stiffness = np.zeros((n_dof, n_dof), dtype=float)
    member_geometry = []

    for index, pair in enumerate(members):
        if len(pair) != 2:
            raise ValueError(f"Member {index + 1} must contain two node indices.")
        i, j = map(int, pair)
        if i == j or min(i, j) < 0 or max(i, j) >= len(nodes):
            raise ValueError(f"Member {index + 1} has an invalid node connection.")
        dx, dy = nodes[j] - nodes[i]
        length = float(np.hypot(dx, dy))
        if length <= 1e-12:
            raise ValueError(f"Member {index + 1} has zero length. Check node coordinates.")
        c, s = dx / length, dy / length
        k = (youngs_modulus * area / length) * np.array([
            [c*c, c*s, -c*c, -c*s],
            [c*s, s*s, -c*s, -s*s],
            [-c*c, -c*s, c*c, c*s],
            [-c*s, -s*s, c*s, s*s],
        ])
        dofs = [2*i, 2*i+1, 2*j, 2*j+1]
        stiffness[np.ix_(dofs, dofs)] += k
        member_geometry.append((dofs, c, s, length))

    force_vector = np.zeros(n_dof, dtype=float)
    for dof, value in loads.items():
        dof = int(dof)
        if not 0 <= dof < n_dof:
            raise ValueError("A load refers to a node that does not exist.")
        force_vector[dof] += float(value)

    fixed = sorted(set(int(d) for d in restrained_dofs))
    if any(d < 0 or d >= n_dof for d in fixed):
        raise ValueError("A support refers to a degree of freedom that does not exist.")
    free = [d for d in range(n_dof) if d not in fixed]
    if not free:
        raise ValueError("All degrees of freedom are restrained.")

    kff = stiffness[np.ix_(free, free)]
    ff = force_vector[free]
    if np.linalg.matrix_rank(kff) < len(free):
        raise ValueError(
            "The structure is unstable or insufficiently supported. "
            "Check the member layout and support conditions."
        )

    displacement = np.zeros(n_dof, dtype=float)
    displacement[free] = np.linalg.solve(kff, ff)
    reactions = stiffness @ displacement - force_vector

    member_forces = []
    for dofs, c, s, length in member_geometry:
        u = displacement[dofs]
        extension = np.dot(np.array([-c, -s, c, s]), u)
        member_forces.append(float(youngs_modulus * area / length * extension))

    return displacement, reactions, np.asarray(member_forces)

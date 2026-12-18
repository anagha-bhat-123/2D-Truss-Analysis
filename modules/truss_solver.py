
import numpy as np


def analyze_truss(nodes, members, E, A, loads, restrained_dofs):
    """
    2D Truss Analysis using the Direct Stiffness Method.

    nodes: [(x, y), ...]
    members: [(start_node, end_node), ...]
    loads: {dof_number: force}
    restrained_dofs: list of fixed DOF numbers
    """

    nodes = np.asarray(nodes, dtype=float)
    number_of_nodes = len(nodes)
    total_dofs = 2 * number_of_nodes

    K = np.zeros((total_dofs, total_dofs))
    F = np.zeros(total_dofs)

    # Apply external loads
    for dof, force in loads.items():
        F[dof] = force

    # Assemble global stiffness matrix
    member_data = []

    for start, end in members:
        x1, y1 = nodes[start]
        x2, y2 = nodes[end]

        dx = x2 - x1
        dy = y2 - y1
        length = np.hypot(dx, dy)

        if length == 0:
            raise ValueError("Two connected nodes cannot have zero distance.")

        c = dx / length
        s = dy / length

        k = (E * A / length) * np.array([
            [c*c, c*s, -c*c, -c*s],
            [c*s, s*s, -c*s, -s*s],
            [-c*c, -c*s, c*c, c*s],
            [-c*s, -s*s, c*s, s*s]
        ])

        dofs = [
            2 * start, 2 * start + 1,
            2 * end, 2 * end + 1
        ]

        for a in range(4):
            for b in range(4):
                K[dofs[a], dofs[b]] += k[a, b]

        member_data.append((start, end, length, c, s, dofs))

    # Find free degrees of freedom
    restrained = set(restrained_dofs)
    free = [i for i in range(total_dofs) if i not in restrained]

    # Solve for nodal displacements
    displacement = np.zeros(total_dofs)

    try:
        displacement[free] = np.linalg.solve(
            K[np.ix_(free, free)],
            F[free]
        )
    except np.linalg.LinAlgError:
        raise ValueError(
            "Structure is unstable or improperly supported."
        )

    # Calculate support reactions
    reactions = K @ displacement - F

    # Calculate axial force in each member
    member_forces = []

    for start, end, length, c, s, dofs in member_data:
        u = displacement[dofs]

        extension = np.dot(
            np.array([-c, -s, c, s]), u
        )

        force = (E * A / length) * extension
        member_forces.append(force)

    return displacement, reactions, member_forces

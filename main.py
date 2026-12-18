
import numpy as np
from modules.truss_solver import analyze_truss
from modules.visualization import draw_truss


# 1. Define nodes (coordinates in metres)
nodes = [
    (0, 0),
    (4, 0),
    (2, 3)
]

# 2. Connect nodes to create members
members = [
    (0, 1),
    (0, 2),
    (1, 2)
]

# 3. Material properties
E = 200e9
A = 0.001

# 4. Apply a 10 kN downward load at Node 2
loads = {
    5: -10000
}

# 5. Define supports
restrained_dofs = [0, 1, 3]


# 6. Perform structural analysis
try:
    displacement, reactions, forces = analyze_truss(
        nodes,
        members,
        E,
        A,
        loads,
        restrained_dofs
    )

    print("\n================================")
    print("     2D TRUSS ANALYSIS RESULTS")
    print("================================")

    print("\nSUPPORT REACTIONS")

    for dof in restrained_dofs:
        print(f"DOF {dof}: {reactions[dof]:.2f} N")

    print("\nMEMBER FORCES")

    for i, force in enumerate(forces):
        status = "TENSION" if force > 0 else "COMPRESSION"
        print(
            f"Member {i+1}: {abs(force):.2f} N - {status}"
        )

    print("\nNODAL DISPLACEMENTS")

    for i in range(len(nodes)):
        print(
            f"Node {i}: "
            f"X = {displacement[2*i]:.8f} m, "
            f"Y = {displacement[2*i+1]:.8f} m"
        )

    # 7. Draw the truss
    draw_truss(nodes, members, forces)

except (ValueError, np.linalg.LinAlgError) as error:
    print("Analysis error:", error)

    print("================================")
print("2D TRUSS ANALYSIS PROJECT")
print("================================")

print("Python is running successfully!")

print("Project is ready.")


import matplotlib.pyplot as plt


def draw_truss(nodes, members, forces):
    fig, ax = plt.subplots(figsize=(10, 6))

    for i, (start, end) in enumerate(members):
        x1, y1 = nodes[start]
        x2, y2 = nodes[end]

        force = forces[i]

        if force >= 0:
            color = "blue"
            status = "Tension"
        else:
            color = "red"
            status = "Compression"

        ax.plot(
            [x1, x2],
            [y1, y2],
            color=color,
            linewidth=3
        )

        mx = (x1 + x2) / 2
        my = (y1 + y2) / 2

        ax.text(
            mx, my,
            f"M{i+1}: {abs(force):.0f} N\n{status}",
            fontsize=9,
            ha="center",
            bbox=dict(facecolor="white", alpha=0.8)
        )

    for i, (x, y) in enumerate(nodes):
        ax.scatter(x, y, color="black", s=65, zorder=3)
        ax.text(x, y + 0.15, f"Node {i}", ha="center")

    ax.set_title("2D Truss Structure Analysis")
    ax.set_xlabel("X Coordinate (m)")
    ax.set_ylabel("Y Coordinate (m)")
    ax.grid(True)
    ax.axis("equal")

    plt.tight_layout()
    plt.show()

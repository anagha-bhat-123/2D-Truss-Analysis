
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import math

from modules.truss_solver import analyze_truss
from modules.visualization import draw_truss


class TrussApp:

    def __init__(self, root):
        self.root = root
        self.root.title("2D Truss Analysis System")
        self.root.geometry("1250x850")
        self.root.minsize(1050, 700)
        self.root.configure(bg="#101827")

        self.nodes = []
        self.members = []
        self.loads = []

        self.create_dashboard()

    # ---------------- DASHBOARD ----------------

    def create_dashboard(self):

        header = tk.Frame(self.root, bg="#101827")
        header.pack(fill="x", pady=15)

        tk.Label(
            header,
            text="2D TRUSS ANALYSIS SYSTEM",
            font=("Arial", 22, "bold"),
            bg="#101827",
            fg="white"
        ).pack()

        tk.Label(
            header,
            text="Structural Analysis and Visualization Tool",
            font=("Arial", 11),
            bg="#101827",
            fg="#94A3B8"
        ).pack(pady=5)

        main = tk.Frame(self.root, bg="#101827")
        main.pack(fill="both", expand=True, padx=15, pady=10)

        # LEFT SCROLLABLE PANEL

        left_container = tk.Frame(
            main, bg="#1E293B", width=380
        )
        left_container.pack(
            side="left", fill="y", padx=(0, 12)
        )
        left_container.pack_propagate(False)

        canvas = tk.Canvas(
            left_container,
            bg="#1E293B",
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            left_container,
            orient="vertical",
            command=canvas.yview
        )

        self.left = tk.Frame(
            canvas, bg="#1E293B", padx=15, pady=15
        )

        window_id = canvas.create_window(
            (0, 0), window=self.left, anchor="nw"
        )

        self.left.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window_id, width=event.width
            )
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # RIGHT PANEL

        right = tk.Frame(
            main, bg="#1E293B", padx=18, pady=18
        )
        right.pack(side="left", fill="both", expand=True)

        # NODE SECTION

        self.section_title(
            self.left, "1. CUSTOM NODE CREATION"
        )

        self.x_entry = self.add_input(
            self.left, "X Coordinate (m)", "0"
        )

        self.y_entry = self.add_input(
            self.left, "Y Coordinate (m)", "0"
        )

        self.make_button(
            self.left, "+ ADD NODE",
            self.add_node, "#2563EB"
        )

        self.node_list = tk.Listbox(
            self.left,
            height=4,
            bg="#0F172A",
            fg="white",
            selectbackground="#2563EB",
            font=("Consolas", 10)
        )
        self.node_list.pack(fill="x", pady=7)

        self.make_button(
            self.left, "REMOVE SELECTED NODE",
            self.remove_node, "#DC2626"
        )

        self.make_button(
            self.left, "CLEAR ALL",
            self.clear_nodes, "#475569"
        )

        # MEMBER SECTION

        self.section_title(
            self.left, "2. MEMBER CONNECTION"
        )

        tk.Label(
            self.left,
            text="Starting Node",
            bg="#1E293B",
            fg="white"
        ).pack(anchor="w")

        self.start_combo = ttk.Combobox(
            self.left,
            state="readonly",
            font=("Arial", 10)
        )
        self.start_combo.pack(fill="x", pady=5)

        tk.Label(
            self.left,
            text="Ending Node",
            bg="#1E293B",
            fg="white"
        ).pack(anchor="w")

        self.end_combo = ttk.Combobox(
            self.left,
            state="readonly",
            font=("Arial", 10)
        )
        self.end_combo.pack(fill="x", pady=5)

        self.make_button(
            self.left, "+ ADD MEMBER",
            self.add_member, "#0891B2"
        )

        self.member_list = tk.Listbox(
            self.left,
            height=4,
            bg="#0F172A",
            fg="white",
            selectbackground="#2563EB",
            font=("Consolas", 10)
        )
        self.member_list.pack(fill="x", pady=7)

        self.make_button(
            self.left, "REMOVE SELECTED MEMBER",
            self.remove_member, "#DC2626"
        )

        # LOAD SECTION

        self.section_title(
            self.left, "3. CUSTOM LOAD APPLICATION"
        )

        tk.Label(
            self.left,
            text="Select Node",
            bg="#1E293B",
            fg="white"
        ).pack(anchor="w")

        self.load_node_combo = ttk.Combobox(
            self.left,
            state="readonly",
            font=("Arial", 10)
        )
        self.load_node_combo.pack(fill="x", pady=5)

        self.fx_entry = self.add_input(
            self.left, "Horizontal Load Fx (N)", "0"
        )

        self.fy_entry = self.add_input(
            self.left, "Vertical Load Fy (N)", "-5000"
        )

        self.make_button(
            self.left, "+ APPLY LOAD",
            self.add_load, "#D97706"
        )

        self.load_list = tk.Listbox(
            self.left,
            height=5,
            bg="#0F172A",
            fg="white",
            selectbackground="#2563EB",
            font=("Consolas", 10)
        )
        self.load_list.pack(fill="x", pady=7)

        self.make_button(
            self.left, "REMOVE SELECTED LOAD",
            self.remove_load, "#DC2626"
        )

        self.count_label = tk.Label(
            self.left,
            text="Nodes: 0 | Members: 0 | Loads: 0",
            bg="#1E293B",
            fg="#38BDF8",
            font=("Arial", 10, "bold")
        )
        self.count_label.pack(anchor="w", pady=12)

        # RIGHT PANEL

        tk.Label(
            right,
            text="TRUSS ANALYSIS DASHBOARD",
            font=("Arial", 15, "bold"),
            bg="#1E293B",
            fg="white"
        ).pack(anchor="w")

        self.output = tk.Text(
            right,
            bg="#0F172A",
            fg="#E2E8F0",
            font=("Consolas", 10),
            relief="flat",
            padx=15,
            pady=15
        )
        self.output.pack(fill="both", expand=True, pady=12)

        self.make_button(
            right,
            "PREVIEW TRUSS WITH LOADS",
            self.preview_truss,
            "#16A34A"
        )

        self.make_button(
            right,
            "PREVIEW NODES",
            self.preview_nodes,
            "#475569"
        )

        self.make_button(
            right,
            "RUN SAMPLE TRIANGLE ANALYSIS",
            self.analyse_sample,
            "#2563EB"
        )

        self.update_lists()

    # ---------------- UI HELPERS ----------------

    def section_title(self, parent, title):

        tk.Label(
            parent,
            text=title,
            bg="#1E293B",
            fg="white",
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(14, 8))

    def add_input(self, parent, label, default):

        tk.Label(
            parent,
            text=label,
            bg="#1E293B",
            fg="#CBD5E1"
        ).pack(anchor="w")

        entry = tk.Entry(
            parent,
            bg="#0F172A",
            fg="white",
            insertbackground="white",
            relief="flat",
            font=("Arial", 10)
        )

        entry.insert(0, default)
        entry.pack(fill="x", ipady=7, pady=5)

        return entry

    def make_button(self, parent, text, command, color):

        tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            pady=8
        ).pack(fill="x", pady=5)

    # ---------------- NODE METHODS ----------------

    def add_node(self):

        try:
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())

            if not math.isfinite(x) or not math.isfinite(y):
                raise ValueError

            for old_x, old_y in self.nodes:
                if (
                    math.isclose(x, old_x, abs_tol=1e-9)
                    and math.isclose(y, old_y, abs_tol=1e-9)
                ):
                    messagebox.showwarning(
                        "Duplicate Node",
                        "A node already exists at these coordinates."
                    )
                    return

            self.nodes.append((x, y))

            self.x_entry.delete(0, "end")
            self.y_entry.delete(0, "end")

            self.x_entry.insert(0, "0")
            self.y_entry.insert(0, "0")

            self.update_lists()

        except ValueError:
            messagebox.showerror(
                "Input Error",
                "Enter valid finite numerical coordinates."
            )

    def remove_node(self):

        selected = self.node_list.curselection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Select a node first."
            )
            return

        index = selected[0]

        updated_members = []

        for a, b in self.members:

            if a == index or b == index:
                continue

            if a > index:
                a -= 1

            if b > index:
                b -= 1

            updated_members.append((a, b))

        self.members = updated_members

        updated_loads = []

        for node, fx, fy in self.loads:

            if node == index:
                continue

            if node > index:
                node -= 1

            updated_loads.append((node, fx, fy))

        self.loads = updated_loads

        self.nodes.pop(index)

        self.update_lists()

    def clear_nodes(self):

        if not self.nodes:
            return

        if messagebox.askyesno(
            "Clear Structure",
            "Remove all nodes, members and loads?"
        ):

            self.nodes.clear()
            self.members.clear()
            self.loads.clear()

            self.update_lists()

    # ---------------- MEMBER METHODS ----------------

    def add_member(self):

        if len(self.nodes) < 2:
            messagebox.showwarning(
                "Not Enough Nodes",
                "Create at least two nodes first."
            )
            return

        # Read selected dropdown indices directly
        start = self.start_combo.current()
        end = self.end_combo.current()

        if start == -1 or end == -1:
            messagebox.showwarning(
                "Selection Required",
                "Select both starting and ending nodes."
            )
            return

        if start == end:
            messagebox.showwarning(
                "Invalid Connection",
                "Starting and ending nodes must be different."
            )
            return

        new_member = tuple(sorted((start, end)))

        existing_members = [
            tuple(sorted(member))
            for member in self.members
        ]

        if new_member in existing_members:
            messagebox.showwarning(
                "Duplicate Member",
                "These nodes are already connected."
            )
            return

        self.members.append((start, end))

        self.update_lists()

        messagebox.showinfo(
            "Member Added",
            f"Member created between Node {start} and Node {end}."
        )

    def remove_member(self):

        selected = self.member_list.curselection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Select a member first."
            )
            return

        self.members.pop(selected[0])

        self.update_lists()

    # ---------------- LOAD METHODS ----------------

    def add_load(self):

        if not self.nodes:
            messagebox.showwarning(
                "No Nodes",
                "Create nodes before applying loads."
            )
            return

        node = self.load_node_combo.current()

        if node == -1:
            messagebox.showwarning(
                "Selection Required",
                "Select a node."
            )
            return

        try:
            fx = float(self.fx_entry.get())
            fy = float(self.fy_entry.get())

            if not math.isfinite(fx) or not math.isfinite(fy):
                raise ValueError

            if math.isclose(fx, 0, abs_tol=1e-12) and math.isclose(
                fy, 0, abs_tol=1e-12
            ):
                messagebox.showwarning(
                    "Zero Load",
                    "Enter a non-zero force."
                )
                return

            self.loads.append((node, fx, fy))

            self.fx_entry.delete(0, "end")
            self.fy_entry.delete(0, "end")

            self.fx_entry.insert(0, "0")
            self.fy_entry.insert(0, "-5000")

            self.update_lists()

        except ValueError:
            messagebox.showerror(
                "Load Input Error",
                "Enter valid numerical force values."
            )

    def remove_load(self):

        selected = self.load_list.curselection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Select a load first."
            )
            return

        self.loads.pop(selected[0])

        self.update_lists()

    # ---------------- UPDATE ALL LISTS ----------------

    def update_lists(self):

        self.node_list.delete(0, "end")
        self.member_list.delete(0, "end")
        self.load_list.delete(0, "end")

        for i, (x, y) in enumerate(self.nodes):

            self.node_list.insert(
                "end",
                f"Node {i}: ({x:g}, {y:g})"
            )

        for i, (a, b) in enumerate(self.members):

            self.member_list.insert(
                "end",
                f"Member {i+1}: Node {a} - Node {b}"
            )

        for i, (node, fx, fy) in enumerate(self.loads):

            self.load_list.insert(
                "end",
                f"Load {i+1}: N{node}, Fx={fx:g}, Fy={fy:g}"
            )

        options = [
            f"Node {i}"
            for i in range(len(self.nodes))
        ]

        # Preserve valid selections while refreshing dropdowns
        for combo, default in [
            (self.start_combo, 0),
            (self.end_combo, 1),
            (self.load_node_combo, 0)
        ]:

            old_index = combo.current()

            combo["values"] = options

            if options:
                if 0 <= old_index < len(options):
                    combo.current(old_index)
                else:
                    combo.current(
                        min(default, len(options) - 1)
                    )
            else:
                combo.set("")

        self.count_label.config(
            text=(
                f"Nodes: {len(self.nodes)} | "
                f"Members: {len(self.members)} | "
                f"Loads: {len(self.loads)}"
            )
        )

        self.output.delete("1.0", "end")

        self.output.insert(
            "end",
            "CURRENT TRUSS STRUCTURE\n"
            "========================\n\n"
        )

        self.output.insert("end", "NODES\n")

        for i, (x, y) in enumerate(self.nodes):

            self.output.insert(
                "end",
                f"Node {i}: X={x:g}, Y={y:g}\n"
            )

        self.output.insert("end", "\nMEMBERS\n")

        for i, (a, b) in enumerate(self.members):

            self.output.insert(
                "end",
                f"Member {i+1}: Node {a} - Node {b}\n"
            )

        self.output.insert("end", "\nAPPLIED LOADS\n")

        for i, (node, fx, fy) in enumerate(self.loads):

            self.output.insert(
                "end",
                f"Load {i+1}: Node {node}, "
                f"Fx={fx:g} N, Fy={fy:g} N\n"
            )

    # ---------------- NODE PREVIEW ----------------

    def preview_nodes(self):

        if not self.nodes:
            messagebox.showwarning(
                "No Nodes",
                "Add nodes first."
            )
            return

        fig, ax = plt.subplots(figsize=(9, 6))

        x = [p[0] for p in self.nodes]
        y = [p[1] for p in self.nodes]

        ax.scatter(x, y, color="blue", s=85)

        for i, (px, py) in enumerate(self.nodes):

            ax.annotate(
                f"Node {i}",
                (px, py),
                xytext=(7, 7),
                textcoords="offset points"
            )

        ax.set_title("Custom Node Preview")
        ax.set_xlabel("X Coordinate (m)")
        ax.set_ylabel("Y Coordinate (m)")
        ax.grid(True)
        ax.set_aspect("equal", adjustable="datalim")

        plt.tight_layout()
        plt.show()

    # ---------------- TRUSS PREVIEW ----------------

    def preview_truss(self):

        if len(self.nodes) < 2:
            messagebox.showwarning(
                "Insufficient Nodes",
                "Add at least two nodes."
            )
            return

        if not self.members:
            messagebox.showwarning(
                "No Members",
                "Connect nodes first."
            )
            return

        fig, ax = plt.subplots(figsize=(10, 7))

        for i, (a, b) in enumerate(self.members):

            x1, y1 = self.nodes[a]
            x2, y2 = self.nodes[b]

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#2563EB",
                linewidth=2.5
            )

            ax.text(
                (x1+x2)/2,
                (y1+y2)/2,
                f"M{i+1}",
                fontsize=9,
                bbox=dict(
                    facecolor="white",
                    alpha=0.8
                )
            )

        for i, (x, y) in enumerate(self.nodes):

            ax.scatter(
                x, y,
                color="black",
                s=70,
                zorder=4
            )

            ax.annotate(
                f"Node {i}",
                (x, y),
                xytext=(6, 8),
                textcoords="offset points"
            )

        x_range = max(
            max(x for x, y in self.nodes) -
            min(x for x, y in self.nodes),
            1
        )

        y_range = max(
            max(y for x, y in self.nodes) -
            min(y for x, y in self.nodes),
            1
        )

        arrow_length = 0.45 * min(x_range, y_range)

        for node, fx, fy in self.loads:

            x, y = self.nodes[node]

            magnitude = math.hypot(fx, fy)

            if magnitude == 0:
                continue

            dx = fx / magnitude * arrow_length
            dy = fy / magnitude * arrow_length

            ax.annotate(
                "",
                xy=(x, y),
                xytext=(x-dx, y-dy),
                arrowprops=dict(
                    arrowstyle="->",
                    color="red",
                    lw=2.5
                ),
                zorder=5
            )

            ax.text(
                x-dx,
                y-dy,
                f"({fx:g}, {fy:g}) N",
                color="red",
                fontsize=8,
                bbox=dict(
                    facecolor="white",
                    alpha=0.85
                )
            )

        ax.set_title("2D Truss Structure with Applied Loads")
        ax.set_xlabel("X Coordinate (m)")
        ax.set_ylabel("Y Coordinate (m)")
        ax.grid(True)
        ax.set_aspect("equal", adjustable="datalim")

        plt.tight_layout()
        plt.show()

    # ---------------- SAMPLE TRIANGLE ANALYSIS ----------------

    def analyse_sample(self):

        try:
            nodes = [
                (0, 0),
                (4, 0),
                (2, 3)
            ]

            members = [
                (0, 1),
                (0, 2),
                (1, 2)
            ]

            u, reactions, forces = analyze_truss(
                nodes,
                members,
                200e9,
                0.001,
                {5: -10000},
                [0, 1, 3]
            )

            self.output.delete("1.0", "end")

            self.output.insert(
                "end",
                "SAMPLE TRIANGLE ANALYSIS\n"
                "========================\n\n"
            )

            for i, force in enumerate(forces):

                status = (
                    "TENSION" if force > 0
                    else "COMPRESSION"
                )

                self.output.insert(
                    "end",
                    f"Member {i+1}: "
                    f"{abs(force):.2f} N - {status}\n"
                )

            self.output.insert(
                "end",
                "\nSUPPORT REACTIONS\n"
            )

            for dof in [0, 1, 3]:

                self.output.insert(
                    "end",
                    f"DOF {dof}: {reactions[dof]:.2f} N\n"
                )

            draw_truss(nodes, members, forces)

        except Exception as error:

            messagebox.showerror(
                "Analysis Error",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()
    app = TrussApp(root)
    root.mainloop()

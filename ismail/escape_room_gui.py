import random
import tkinter as tk
from tkinter import ttk

from escape_room_backend import (rooms, default_costs, algorithms, solve,
                                 step_cost, blank_room, find_cell)


# ---------- COLORS AND SETTINGS ----------

BG = "#1b1d26"
PANEL = "#262938"
TEXT = "#f2f2f2"
MUTED = "#9aa0b4"

TILE_COLORS = {"#": "#4a4d5c", ".": "#e9e4d4", "g": "#7cb342",
               "~": "#8d6e4c", "w": "#4fa3e0"}
KEY_COLORS = {"a": "#e53935", "b": "#1e88e5", "c": "#8e24aa"}

TOOLS = [("Wall", "#"), ("Floor", "."), ("Grass", "g"), ("Mud", "~"),
         ("Water", "w"), ("Start", "S"), ("Exit", "E"),
         ("Key A", "a"), ("Key B", "b"), ("Key C", "c"),
         ("Door A", "A"), ("Door B", "B"), ("Door C", "C")]

COST_NAMES = [("Floor", "."), ("Grass", "g"), ("Mud", "~"),
              ("Water", "w"), ("Key cell", "key"), ("Door cell", "door")]

CANVAS_W = 760
CANVAS_H = 520


class EscapeRoomApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Escape Room AI Solver")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.grid = []
        self.costs = dict(default_costs)
        self.cell_size = 50
        self.offset_x = 0
        self.offset_y = 0
        self.tile_items = {}

        # run state: "edit", "anim", "play" or "done"
        self.state = "edit"
        self.anim_job = None
        self.result = None
        self.keys_held = set()
        self.taken_keys = set()
        self.dotted = set()
        self.live_cost = 0
        self.live_steps = 0
        self.player_cell = None
        self.px = 0
        self.py = 0
        self.moving = False

        self.build_ui()
        self.load_grid([list(row) for row in rooms["maze"]])

    # ---------- BUILDING THE WINDOW ----------

    def build_ui(self):
        tk.Label(self.root, text="Escape Room AI Solver",
                 font=("Segoe UI", 18, "bold"), bg=BG, fg=TEXT
                 ).grid(row=0, column=0, columnspan=3, pady=(10, 0))
        tk.Label(self.root, text="Design a room, set the costs, then watch an algorithm escape it or play it yourself",
                 font=("Segoe UI", 10), bg=BG, fg=MUTED
                 ).grid(row=1, column=0, columnspan=3, pady=(0, 8))

        self.build_left_panel()

        self.canvas = tk.Canvas(self.root, width=CANVAS_W, height=CANVAS_H,
                                bg=BG, highlightthickness=0, takefocus=1)
        self.canvas.grid(row=2, column=1, padx=6)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.paint)
        self.canvas.bind("<Key>", self.on_key)

        self.build_right_panel()

        self.status_var = tk.StringVar()
        tk.Label(self.root, textvariable=self.status_var, font=("Segoe UI", 11),
                 bg=PANEL, fg=TEXT, anchor="w", padx=12, pady=6
                 ).grid(row=3, column=0, columnspan=3, sticky="we", padx=12, pady=10)

    def label(self, parent, text, top=0):
        tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"),
                 bg=PANEL, fg=TEXT).pack(anchor="w", pady=(top, 3))

    def build_left_panel(self):
        left = tk.Frame(self.root, bg=PANEL, padx=12, pady=10)
        left.grid(row=2, column=0, sticky="n", padx=(12, 0))

        self.label(left, "Preset rooms")
        self.room_var = tk.StringVar(value="maze")
        self.room_box = ttk.Combobox(left, textvariable=self.room_var,
                                     values=list(rooms.keys()), state="readonly", width=16)
        self.room_box.pack()
        self.room_box.bind("<<ComboboxSelected>>", self.on_preset)

        self.label(left, "Room size", top=10)
        size = tk.Frame(left, bg=PANEL)
        size.pack(anchor="w")
        self.rows_var = tk.IntVar(value=9)
        self.cols_var = tk.IntVar(value=11)
        tk.Spinbox(size, from_=4, to=12, width=3, textvariable=self.rows_var).pack(side="left")
        tk.Label(size, text=" x ", bg=PANEL, fg=TEXT).pack(side="left")
        tk.Spinbox(size, from_=4, to=18, width=3, textvariable=self.cols_var).pack(side="left")
        tk.Label(size, text=" rows x cols", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 8)).pack(side="left")

        self.new_btn = ttk.Button(left, text="New blank room", command=self.on_new_room)
        self.new_btn.pack(fill="x", pady=(6, 2))
        self.random_btn = ttk.Button(left, text="Random walls", command=self.on_random)
        self.random_btn.pack(fill="x")

        self.label(left, "Paint with (click + drag)", top=10)
        self.tool_var = tk.StringVar(value="#")
        tools = tk.Frame(left, bg=PANEL)
        tools.pack()
        for i, (name, symbol) in enumerate(TOOLS):
            ttk.Radiobutton(tools, text=name, value=symbol, variable=self.tool_var,
                            style="Toolbutton", width=8
                            ).grid(row=i // 2, column=i % 2, padx=1, pady=1)

    def build_right_panel(self):
        right = tk.Frame(self.root, bg=PANEL, padx=12, pady=10)
        right.grid(row=2, column=2, sticky="n", padx=(0, 12))

        self.label(right, "Algorithm")
        self.algo_var = tk.StringVar(value="A*")
        self.algo_box = ttk.Combobox(right, textvariable=self.algo_var,
                                     values=list(algorithms.keys()), state="readonly", width=18)
        self.algo_box.pack()

        self.label(right, "Speed", top=8)
        self.speed_var = tk.IntVar(value=60)
        tk.Scale(right, from_=300, to=5, orient="horizontal", variable=self.speed_var,
                 showvalue=False, bg=PANEL, fg=TEXT, highlightthickness=0,
                 length=160).pack()
        tk.Label(right, text="slow  <---->  fast", font=("Segoe UI", 8),
                 bg=PANEL, fg=MUTED).pack()

        self.solve_btn = ttk.Button(right, text="Solve with AI", command=self.on_solve)
        self.solve_btn.pack(fill="x", pady=(8, 2))
        self.play_btn = ttk.Button(right, text="Play it myself", command=self.on_play)
        self.play_btn.pack(fill="x", pady=2)
        self.reset_btn = ttk.Button(right, text="Reset", command=self.on_reset)
        self.reset_btn.pack(fill="x", pady=2)
        self.compare_btn = ttk.Button(right, text="Compare all algorithms",
                                      command=self.show_comparison)
        self.compare_btn.pack(fill="x", pady=2)

        self.label(right, "Cell costs (1 - 20)", top=10)
        self.cost_vars = {}
        for name, key in COST_NAMES:
            row = tk.Frame(right, bg=PANEL)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=name, bg=PANEL, fg=TEXT, width=10, anchor="w").pack(side="left")
            var = tk.IntVar(value=default_costs[key])
            tk.Spinbox(row, from_=1, to=20, width=4, textvariable=var,
                       command=self.redraw_all).pack(side="right")
            self.cost_vars[key] = var

        self.label(right, "Statistics", top=10)
        self.stat_vars = {}
        for name in ["Status", "Explored nodes", "Steps", "Total cost", "Time (ms)", "Keys"]:
            row = tk.Frame(right, bg=PANEL)
            row.pack(fill="x")
            tk.Label(row, text=name + ":", bg=PANEL, fg=MUTED).pack(side="left")
            var = tk.StringVar(value="-")
            tk.Label(row, textvariable=var, bg=PANEL, fg=TEXT,
                     font=("Segoe UI", 10, "bold")).pack(side="right")
            self.stat_vars[name] = var

    # ---------- SMALL HELPERS ----------

    def set_status(self, text):
        self.status_var.set(text)

    def read_costs(self):
        costs = {}
        for key, var in self.cost_vars.items():
            try:
                value = int(var.get())
            except (tk.TclError, ValueError):
                value = default_costs[key]
            costs[key] = min(20, max(1, value))
        return costs

    def cell_box(self, r, c):
        s = self.cell_size
        x1 = self.offset_x + c * s
        y1 = self.offset_y + r * s
        return x1, y1, x1 + s, y1 + s

    def cell_center(self, cell):
        x1, y1, x2, y2 = self.cell_box(cell[0], cell[1])
        return (x1 + x2) / 2, (y1 + y2) / 2

    def set_buttons(self, enabled):
        state = "normal" if enabled else "disabled"
        for button in [self.solve_btn, self.play_btn, self.compare_btn,
                       self.new_btn, self.random_btn]:
            button.config(state=state)
        box_state = "readonly" if enabled else "disabled"
        self.room_box.config(state=box_state)
        self.algo_box.config(state=box_state)

    def check_room(self):
        flat = "".join("".join(row) for row in self.grid)
        if flat.count("S") != 1 or flat.count("E") != 1:
            self.set_status("The room needs exactly one Start (S) and one Exit (E).")
            return False
        return True

    def show_stats(self):
        self.stat_vars["Steps"].set(str(self.live_steps))
        self.stat_vars["Total cost"].set(str(self.live_cost))
        keys = ", ".join(sorted(k.upper() for k in self.keys_held))
        self.stat_vars["Keys"].set(keys if keys else "none")

    # ---------- LOADING AND DRAWING THE ROOM ----------

    def load_grid(self, grid):
        self.stop_animation()
        self.grid = grid
        rows = len(grid)
        cols = len(grid[0])
        self.rows_var.set(rows)
        self.cols_var.set(cols)

        self.cell_size = min(CANVAS_W // cols, CANVAS_H // rows, 64)
        self.offset_x = (CANVAS_W - cols * self.cell_size) // 2
        self.offset_y = (CANVAS_H - rows * self.cell_size) // 2

        self.canvas.delete("all")
        self.tile_items = {}
        self.clear_run()
        self.set_status("Paint walls, terrain, keys and doors with the tools on the left. Then solve it or play it.")

    def redraw_all(self):
        self.costs = self.read_costs()
        for r in range(len(self.grid)):
            for c in range(len(self.grid[0])):
                self.draw_tile(r, c)
        self.canvas.tag_raise("dot")
        self.canvas.tag_raise("player")

    def draw_tile(self, r, c):
        for item in self.tile_items.get((r, c), []):
            self.canvas.delete(item)

        cv = self.canvas
        ch = self.grid[r][c]
        x1, y1, x2, y2 = self.cell_box(r, c)
        s = self.cell_size
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        items = []

        color = TILE_COLORS.get(ch, TILE_COLORS["."])
        items.append(cv.create_rectangle(x1, y1, x2, y2, fill=color, outline="#2b2d38"))

        if ch == "#":
            # bricks
            for k in (1 / 3, 2 / 3):
                items.append(cv.create_line(x1, y1 + s * k, x2, y1 + s * k, fill="#363846"))
            items.append(cv.create_line(cx, y1, cx, y1 + s / 3, fill="#363846"))
            items.append(cv.create_line(x1 + s / 4, y1 + s / 3, x1 + s / 4, y1 + 2 * s / 3, fill="#363846"))
            items.append(cv.create_line(x1 + 3 * s / 4, y1 + s / 3, x1 + 3 * s / 4, y1 + 2 * s / 3, fill="#363846"))
            items.append(cv.create_line(cx, y1 + 2 * s / 3, cx, y2, fill="#363846"))

        elif ch == "g":
            for dx in (0.25, 0.5, 0.75):
                items.append(cv.create_line(x1 + s * dx, y1 + s * 0.65, x1 + s * dx, y1 + s * 0.4,
                                            fill="#33691e", width=2))

        elif ch == "~":
            items.append(cv.create_oval(x1 + 0.2 * s, y1 + 0.2 * s, x1 + 0.45 * s, y1 + 0.38 * s,
                                        fill="#6d4c33", outline=""))
            items.append(cv.create_oval(x1 + 0.5 * s, y1 + 0.45 * s, x1 + 0.8 * s, y1 + 0.65 * s,
                                        fill="#6d4c33", outline=""))

        elif ch == "w":
            for dy in (0.3, 0.55):
                items.append(cv.create_line(x1 + 0.15 * s, y1 + (dy + 0.1) * s, x1 + 0.3 * s, y1 + dy * s,
                                            x1 + 0.5 * s, y1 + (dy + 0.1) * s, x1 + 0.7 * s, y1 + dy * s,
                                            x1 + 0.85 * s, y1 + (dy + 0.1) * s,
                                            smooth=True, fill="white", width=2))

        elif ch == "S":
            items.append(cv.create_rectangle(x1 + 0.1 * s, y1 + 0.1 * s, x2 - 0.1 * s, y2 - 0.1 * s,
                                             fill="#43a047", outline="#1b5e20", width=2))
            items.append(cv.create_text(cx, cy, text="START", fill="white",
                                        font=("Segoe UI", max(6, int(s / 6)), "bold")))

        elif ch == "E":
            items.append(cv.create_rectangle(x1 + 0.1 * s, y1 + 0.1 * s, x2 - 0.1 * s, y2 - 0.1 * s,
                                             fill="#ffd54f", outline="#ff6f00", width=3))
            items.append(cv.create_text(cx, cy, text="EXIT", fill="#b71c1c",
                                        font=("Segoe UI", max(6, int(s / 5)), "bold")))

        elif ch in "abc" and (r, c) not in self.taken_keys:
            kc = KEY_COLORS[ch]
            items.append(cv.create_oval(cx - 0.3 * s, cy - 0.15 * s, cx, cy + 0.15 * s,
                                        fill=kc, outline="white", width=2))
            items.append(cv.create_rectangle(cx, cy - 0.04 * s, cx + 0.3 * s, cy + 0.04 * s,
                                             fill=kc, outline="white"))
            items.append(cv.create_rectangle(cx + 0.2 * s, cy + 0.04 * s, cx + 0.26 * s, cy + 0.15 * s,
                                             fill=kc, outline="white"))
            items.append(cv.create_text(cx, cy + 0.32 * s, text=ch.upper(), fill="#333",
                                        font=("Segoe UI", max(6, int(s / 6)), "bold")))

        elif ch in "ABC":
            kc = KEY_COLORS[ch.lower()]
            if ch.lower() in self.keys_held:
                # open door, drawn at the side of the cell
                items.append(cv.create_rectangle(x1 + 0.05 * s, y1 + 0.08 * s, x1 + 0.22 * s, y2 - 0.08 * s,
                                                 fill=kc, outline="#3e2723", width=2))
            else:
                items.append(cv.create_rectangle(x1 + 0.15 * s, y1 + 0.06 * s, x2 - 0.15 * s, y2 - 0.06 * s,
                                                 fill=kc, outline="#3e2723", width=3))
                items.append(cv.create_oval(x2 - 0.35 * s, cy - 0.05 * s, x2 - 0.25 * s, cy + 0.05 * s,
                                            fill="#ffd54f", outline=""))
                items.append(cv.create_text(cx - 0.05 * s, cy, text=ch, fill="white",
                                            font=("Segoe UI", max(8, int(s / 3)), "bold")))

        # show the cost on terrain tiles
        if ch in "g~w":
            items.append(cv.create_text(x2 - 3, y2 - 2, text=str(self.costs[ch]), anchor="se",
                                        fill="white", font=("Segoe UI", max(6, int(s / 6)), "bold")))

        self.tile_items[(r, c)] = items

    def draw_player(self, x, y):
        self.canvas.delete("player")
        u = self.cell_size / 10
        cv = self.canvas
        cv.create_line(x - 0.7 * u, y + 1.8 * u, x - 0.9 * u, y + 3.8 * u, width=3, fill="#263238", tags="player")
        cv.create_line(x + 0.7 * u, y + 1.8 * u, x + 0.9 * u, y + 3.8 * u, width=3, fill="#263238", tags="player")
        cv.create_line(x - 1.3 * u, y - 0.2 * u, x - 2.3 * u, y + 1.4 * u, width=3, fill="#ffcc99", tags="player")
        cv.create_line(x + 1.3 * u, y - 0.2 * u, x + 2.3 * u, y + 1.4 * u, width=3, fill="#ffcc99", tags="player")
        cv.create_rectangle(x - 1.4 * u, y - 0.9 * u, x + 1.4 * u, y + 1.9 * u,
                            fill="#1976d2", outline="black", tags="player")
        cv.create_oval(x - 1.4 * u, y - 3.7 * u, x + 1.4 * u, y - 0.8 * u,
                       fill="#ffcc99", outline="black", tags="player")
        cv.create_rectangle(x - 1.6 * u, y - 4.1 * u, x + 1.6 * u, y - 2.8 * u,
                            fill="#d32f2f", outline="black", tags="player")
        cv.create_oval(x - 0.7 * u, y - 2.6 * u, x - 0.3 * u, y - 2.2 * u, fill="black", tags="player")
        cv.create_oval(x + 0.3 * u, y - 2.6 * u, x + 0.7 * u, y - 2.2 * u, fill="black", tags="player")
        self.px = x
        self.py = y

    def draw_dot(self, cell, color, size):
        x, y = self.cell_center(cell)
        r = self.cell_size * size
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=color,
                                outline="", tags="dot")

    # ---------- EDITING THE ROOM ----------

    def on_click(self, event):
        self.canvas.focus_set()
        self.paint(event)

    def paint(self, event):
        if self.state not in ("edit", "done"):
            return

        c = (event.x - self.offset_x) // self.cell_size
        r = (event.y - self.offset_y) // self.cell_size
        if r < 0 or r >= len(self.grid) or c < 0 or c >= len(self.grid[0]):
            return

        symbol = self.tool_var.get()
        if self.grid[r][c] == symbol:
            return

        if self.state == "done":
            self.clear_run()

        # only one start and one exit
        if symbol in "SE":
            for rr in range(len(self.grid)):
                for cc in range(len(self.grid[0])):
                    if self.grid[rr][cc] == symbol:
                        self.grid[rr][cc] = "."
                        self.draw_tile(rr, cc)

        self.grid[r][c] = symbol
        self.draw_tile(r, c)

    def on_preset(self, event=None):
        self.load_grid([list(row) for row in rooms[self.room_var.get()]])

    def on_new_room(self):
        try:
            rows = min(12, max(4, int(self.rows_var.get())))
            cols = min(18, max(4, int(self.cols_var.get())))
        except (tk.TclError, ValueError):
            rows, cols = 8, 12
        self.load_grid([list(row) for row in blank_room(rows, cols)])

    def on_random(self):
        self.clear_run()
        for r in range(len(self.grid)):
            for c in range(len(self.grid[0])):
                if self.grid[r][c] in ".g~w":
                    self.grid[r][c] = "#" if random.random() < 0.25 else "."
        self.redraw_all()
        self.set_status("Random walls added. It might be unsolvable, that is a good test for the algorithms.")

    # ---------- RESET / STOP ----------

    def stop_animation(self):
        if self.anim_job is not None:
            self.root.after_cancel(self.anim_job)
            self.anim_job = None

    def clear_run(self):
        self.stop_animation()
        self.canvas.delete("dot")
        self.canvas.delete("player")
        self.keys_held = set()
        self.taken_keys = set()
        self.dotted = set()
        self.live_cost = 0
        self.live_steps = 0
        self.moving = False
        self.result = None
        self.state = "edit"
        for name in self.stat_vars:
            self.stat_vars[name].set("-")
        self.redraw_all()
        self.set_buttons(True)

    def on_reset(self):
        self.clear_run()
        self.set_status("Room reset. Edit it, solve it with an algorithm, or play it yourself.")

    # ---------- THE PLAYER WALKING ----------

    def slide_player(self, target, callback, frames=4, wait=15):
        tx, ty = self.cell_center(target)
        dx = (tx - self.px) / frames
        dy = (ty - self.py) / frames

        def step(i):
            if i == frames:
                self.draw_player(tx, ty)
                callback()
                return
            self.canvas.move("player", dx, dy)
            self.anim_job = self.root.after(wait, lambda: step(i + 1))

        step(0)

    def enter_cell(self, cell):
        ch = self.grid[cell[0]][cell[1]]
        self.live_cost += step_cost(ch, self.costs)
        self.live_steps += 1

        if ch in "abc" and cell not in self.taken_keys:
            self.taken_keys.add(cell)
            self.keys_held.add(ch)
            self.draw_tile(cell[0], cell[1])
            # open every door of that key
            for r in range(len(self.grid)):
                for c in range(len(self.grid[0])):
                    if self.grid[r][c] == ch.upper():
                        self.draw_tile(r, c)
            self.set_status("Picked up key " + ch.upper() + "! Door " + ch.upper() + " is open now.")

        self.canvas.tag_raise("dot")
        self.canvas.tag_raise("player")
        self.show_stats()

    # ---------- SOLVE WITH AI ----------

    def on_solve(self):
        if not self.check_room():
            return
        self.clear_run()

        algo = self.algo_var.get()
        self.set_status("Running " + algo + "...")
        self.root.update_idletasks()

        self.result = solve(self.grid, algo, self.costs)
        self.state = "anim"
        self.set_buttons(False)
        self.stat_vars["Status"].set("Searching")
        self.set_status(algo + " is exploring the room (blue dots = explored cells)...")
        self.animate_explored(0)

    def animate_explored(self, i):
        order = self.result["explored_order"]
        batch = max(1, len(order) // 120)

        for k in range(i, min(i + batch, len(order))):
            cell = order[k]
            if cell not in self.dotted:
                self.dotted.add(cell)
                self.draw_dot(cell, "#4fc3f7", 0.1)

        self.canvas.tag_raise("dot")
        self.stat_vars["Explored nodes"].set(str(min(i + batch, len(order))))

        if i + batch >= len(order):
            self.anim_job = self.root.after(300, self.after_explore)
        else:
            delay = max(1, self.speed_var.get() // 3)
            self.anim_job = self.root.after(delay, lambda: self.animate_explored(i + batch))

    def after_explore(self):
        r = self.result
        self.stat_vars["Explored nodes"].set(str(r["explored"]))
        self.stat_vars["Time (ms)"].set("%.3f" % r["time_ms"])

        if not r["found"]:
            self.stat_vars["Status"].set("No path")
            self.set_status(r["algorithm"] + " could not find a way out. This room has no solution (or the algorithm failed).")
            self.state = "done"
            self.set_buttons(True)
            return

        start = r["path"][0]
        x, y = self.cell_center(start)
        self.draw_player(x, y)
        self.stat_vars["Status"].set("Walking")
        self.set_status("Found a path! The explorer is walking it now.")
        self.walk_step(1)

    def walk_step(self, i):
        path = self.result["path"]

        if i >= len(path):
            self.finish_walk()
            return

        cell = path[i]
        wait = max(5, self.speed_var.get() // 4)

        def arrived():
            self.enter_cell(cell)
            self.draw_dot(cell, "#ffd54f", 0.13)
            self.canvas.tag_raise("player")
            self.walk_step(i + 1)

        self.slide_player(cell, arrived, frames=4, wait=wait)

    def finish_walk(self):
        r = self.result
        self.stat_vars["Status"].set("Escaped!")
        self.stat_vars["Total cost"].set(str(r["cost"]))
        self.stat_vars["Steps"].set(str(len(r["path"]) - 1))
        self.set_status("Escaped with " + r["algorithm"] + "! Cost " + str(r["cost"]) +
                        " in " + str(len(r["path"]) - 1) + " steps.")
        self.state = "done"
        self.set_buttons(True)

    # ---------- PLAY YOURSELF ----------

    def on_play(self):
        if not self.check_room():
            return
        self.clear_run()
        self.state = "play"
        self.set_buttons(False)

        self.player_cell = find_cell(self.grid, "S")
        x, y = self.cell_center(self.player_cell)
        self.draw_player(x, y)
        self.stat_vars["Status"].set("Playing")
        self.set_status("Your turn! Use the arrow keys or W A S D to reach the EXIT. Collect keys to open doors.")
        self.canvas.focus_set()

    def on_key(self, event):
        if self.state != "play" or self.moving:
            return

        moves = {"Up": (-1, 0), "w": (-1, 0), "Down": (1, 0), "s": (1, 0),
                 "Left": (0, -1), "a": (0, -1), "Right": (0, 1), "d": (0, 1)}
        if event.keysym not in moves:
            return

        dr, dc = moves[event.keysym]
        r = self.player_cell[0] + dr
        c = self.player_cell[1] + dc

        if r < 0 or r >= len(self.grid) or c < 0 or c >= len(self.grid[0]):
            return

        ch = self.grid[r][c]
        if ch == "#":
            self.set_status("That is a wall!")
            return
        if ch in "ABC" and ch.lower() not in self.keys_held:
            self.set_status("Door " + ch + " is locked. Find key " + ch + " first.")
            return

        self.moving = True

        def arrived():
            self.player_cell = (r, c)
            self.enter_cell((r, c))
            self.draw_dot((r, c), "#ffd54f", 0.1)
            self.canvas.tag_raise("player")
            self.moving = False
            if ch == "E":
                self.win_game()

        self.slide_player((r, c), arrived, frames=3, wait=10)

    def win_game(self):
        best = solve(self.grid, "A*", self.costs)
        self.stat_vars["Status"].set("Escaped!")
        self.state = "done"
        self.set_buttons(True)
        self.set_status("You escaped! Your cost: " + str(self.live_cost) +
                        ". Best possible cost (A*): " + str(best["cost"]) + ".")

    # ---------- COMPARISON WINDOW ----------

    def show_comparison(self):
        if not self.check_room():
            return
        self.costs = self.read_costs()
        self.set_status("Running all algorithms...")
        self.root.update_idletasks()

        window = tk.Toplevel(self.root)
        window.title("Algorithm comparison")
        window.configure(bg=BG)

        columns = ("Algorithm", "Found", "Explored", "Steps", "Cost", "Time (ms)")
        table = ttk.Treeview(window, columns=columns, show="headings", height=6)
        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=95, anchor="center")
        table.tag_configure("best", background="#c8e6c9")
        table.pack(padx=15, pady=15)

        rows = []
        for algo_name in algorithms:
            runs = 1 if algo_name == "Genetic" else 10
            total_time = 0
            for i in range(runs):
                res = solve(self.grid, algo_name, self.costs)
                total_time += res["time_ms"]
            rows.append((algo_name, res, total_time / runs))

        found_costs = [res["cost"] for name, res, t in rows if res["found"]]
        lowest = min(found_costs) if found_costs else None

        for algo_name, res, avg_time in rows:
            tag = ()
            if res["found"] and res["cost"] == lowest:
                tag = ("best",)
            table.insert("", "end", tags=tag, values=(
                algo_name, "Yes" if res["found"] else "No", res["explored"],
                len(res["path"]) - 1 if res["found"] else "-",
                res["cost"] if res["found"] else "-", "%.3f" % avg_time))

        note = ("Green = cheapest path found. Time is averaged over 10 runs.\n"
                "Genetic is random (one run), so its result can change each time.")
        tk.Label(window, text=note, bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(pady=(0, 12))
        self.set_status("Comparison finished.")


# ---------- RUN THE APP ----------

if __name__ == "__main__":
    root = tk.Tk()
    app = EscapeRoomApp(root)
    root.mainloop()

import tkinter as tk
import time
import random
import math
from tkinter import messagebox

from .ai import choose_ai_status_message, choose_medium_move
from .animations import interpolate_color, line_endpoint, oval_bounds
from .game_logic import get_winner, get_winning_cells, is_draw
from .statistics import StatisticsStore

try:
    import winsound
except ImportError:
    winsound = None


class TicTacTo:
    MIDNIGHT = "#000000"
    PANEL = "#0A0A0A"
    PANEL_LIGHT = "#1F1F1F"
    PANEL_BORDER = "#252525"
    CYAN = "#52A8FF"
    VIOLET = "#52A8FF"
    QUANTUM_BACKGROUND = "#000000"
    TILE_BLUE = "#0A0A0A"
    TILE_CORE = "#0A0A0A"
    CIRCUIT = "#333333"
    TEXT = "#FFFFFF"
    MUTED = "#999999"
    WHITE = "#FFFFFF"
    SUCCESS = "#62C073"
    FONT_HEAD = ("Inter Display", 28, "normal")
    FONT_MONO = ("Geist Mono", 10, "normal")

    def __init__(self, root):
        self.root = root
        self.root.title("TIC TAC TOE: NEXUS")
        self.root.geometry("1200x800")
        self.root.minsize(1200, 800)
        self.root.configure(bg=self.MIDNIGHT)

        self.current_players = "X"
        self.game_over = False
        self.board = [""] * 9
        self.scores = {"X": 0, "O": 0, "Draw": 0, "Total": 0}
        self.statistics = StatisticsStore()
        self.scores_by_mode = {
            "pvp": self._empty_mode_scores(),
            "pvc": self._empty_mode_scores(),
        }
        self.game_mode = "pvp"
        self.selected_mode = "pvp"
        self.initializing = False
        self.initialization_job = None
        self.load_mode_scores()
        self.ai_thinking = False
        self.ai_job = None
        self.ai_status_jobs = []
        self.match_panel_job = None
        self.post_match_visible = False
        self.match_announcement_state = False
        self.controls_locked = False
        self.button_hover_jobs = {}
        self.sound_enabled = True
        self.sound_available = winsound is not None
        self.last_move_index = None
        self.player_x_name = "PLAYER X"
        self.player_o_name = "PLAYER O"
        self.computer_name = "NEXUS CORE"
        self.board_size = 420
        self.tile_geometry = []
        self.tile_visuals = []
        self.circuit_items = []
        self.connection_map = []
        self.hover_index = None
        self.hover_ring = None
        self.hover_pulse = None
        self.hover_job = None
        self.hover_scale_job = None
        self.animation_jobs = set()
        self.symbol_items = [None] * 9
        self.ripple_items = [None] * 9
        self.winning_cells = ()
        self.winning_player = None
        self.winning_line_items = []
        self.draw_effect_items = []
        self.event_stream = []
        self.event_stream_widget = None
        self.event_sequence = 0
        self.match_started_at = None
        self.ascii_tree_items = []
        self.ascii_particles = []
        self.ascii_shimmer_job = None
        self.ascii_particle_job = None

        self.configure_root_grid()
        self.create_header()
        self.create_player_panel()
        self.create_status()
        self.create_board()
        self.create_cells()
        self.create_scoreboard()
        self.create_actions()
        self.create_match_panel()
        self.create_mode_selection()
        self.create_landing_screen()
        self.create_event_stream()
        self.root.tk.call("raise", self.landing_screen._w)

    def _empty_mode_scores(self):
        return {"X": 0, "O": 0, "Draw": 0, "Total": 0}

    def load_mode_scores(self):
        pvp = self.statistics.get_mode("pvp")
        pvc = self.statistics.get_mode("pvc")
        self.scores_by_mode["pvp"] = {
            "X": pvp["X"],
            "O": pvp["O"],
            "Draw": pvp["Draw"],
            "Total": pvp["Total"],
        }
        self.scores_by_mode["pvc"] = {
            "X": pvc["Human"],
            "O": pvc["Core"],
            "Draw": pvc["Draw"],
            "Total": pvc["Total"],
        }
        self.scores = self.scores_by_mode[self.game_mode]

    def sync_current_scores(self):
        mode_stats = self.statistics.get_mode(self.game_mode)
        if self.game_mode == "pvc":
            self.scores_by_mode["pvc"] = {
                "X": mode_stats["Human"],
                "O": mode_stats["Core"],
                "Draw": mode_stats["Draw"],
                "Total": mode_stats["Total"],
            }
        else:
            self.scores_by_mode["pvp"] = {
                "X": mode_stats["X"],
                "O": mode_stats["O"],
                "Draw": mode_stats["Draw"],
                "Total": mode_stats["Total"],
            }
        self.scores = self.scores_by_mode[self.game_mode]

    def configure_root_grid(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self.main_frame = tk.Frame(
            self.root,
            bg=self.MIDNIGHT,
            padx=36,
            pady=28,
        )
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, minsize=380)

        self.side_panel = tk.Frame(self.main_frame, bg=self.MIDNIGHT)
        self.side_panel.grid(
            row=3,
            column=1,
            rowspan=6,
            sticky="new",
            padx=(24, 0),
        )

    def create_header(self):
        header = tk.Frame(self.main_frame, bg=self.MIDNIGHT)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(1, weight=1)

        logo = tk.Label(
            header,
            text="NEXUS",
            font=("Inter Display", 16, "normal"),
            bg=self.MIDNIGHT,
            fg=self.WHITE,
        )
        logo.grid(row=0, column=0, sticky="w")

        nav = tk.Frame(header, bg=self.MIDNIGHT)
        nav.grid(row=0, column=1)
        for label in ("PLAY", "STATISTICS", "HOW TO PLAY", "SETTINGS"):
            command = (
                self.open_career_stats
                if label == "STATISTICS"
                else self.show_mode_selection
            )
            nav_label = tk.Button(
                nav,
                text=label,
                font=self.FONT_MONO,
                bg=self.MIDNIGHT,
                fg=self.MUTED,
                activebackground=self.PANEL,
                activeforeground=self.WHITE,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=command,
                padx=12,
                pady=7,
            )
            nav_label.pack(side="left")

        initialize = tk.Button(
            header,
            text="INITIALIZE →",
            font=self.FONT_MONO,
            bg=self.WHITE,
            fg="#121212",
            activebackground="#E5E5E5",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.show_mode_selection,
            padx=18,
            pady=9,
        )
        initialize.grid(row=0, column=2, sticky="e")

    def create_player_panel(self):
        panel = tk.Frame(
            self.main_frame,
            bg=self.PANEL,
            highlightbackground=self.PANEL_BORDER,
            highlightcolor=self.PANEL_BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        panel.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)

        self.player_x_label = tk.Label(
            panel,
            text="PLAYER X",
            font=("Geist Mono", 10, "normal"),
            bg=self.PANEL,
            fg=self.CYAN,
            anchor="w",
            highlightthickness=1,
            highlightbackground=self.PANEL_BORDER,
            highlightcolor=self.PANEL_BORDER,
        )
        self.player_x_label.grid(row=0, column=0, sticky="ew", padx=(0, 6), ipady=5)

        self.player_o_label = tk.Label(
            panel,
            text="PLAYER O",
            font=("Geist Mono", 10, "normal"),
            bg=self.PANEL,
            fg=self.VIOLET,
            anchor="e",
            highlightthickness=1,
            highlightbackground=self.PANEL_BORDER,
            highlightcolor=self.PANEL_BORDER,
        )
        self.player_o_label.grid(row=0, column=1, sticky="ew", padx=(6, 0), ipady=5)

        self.active_player_label = tk.Label(
            panel,
            text="ACTIVE: PLAYER X",
            font=("Geist Mono", 9, "normal"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        self.active_player_label.grid(row=1, column=0, columnspan=2, pady=(8, 0))

        self.mode_indicator_label = tk.Label(
            panel,
            text="MODE: PLAYER VS PLAYER",
            font=("Segoe UI", 8, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        self.mode_indicator_label.grid(row=2, column=0, columnspan=2, pady=(6, 0))

    def create_status(self):
        self.status_label = tk.Label(
            self.main_frame,
            text="PLAYER X'S TURN",
            font=("Geist Mono", 11, "normal"),
            bg=self.MIDNIGHT,
            fg=self.CYAN,
            pady=4,
        )
        self.status_label.grid(row=4, column=0, pady=(0, 14), sticky="ew")

    def create_board(self):
        self.board_canvas = tk.Canvas(
            self.main_frame,
            width=self.board_size,
            height=self.board_size,
            bg=self.QUANTUM_BACKGROUND,
            highlightthickness=1,
            highlightbackground=self.CIRCUIT,
            highlightcolor=self.CIRCUIT,
            bd=0,
        )
        self.board_canvas.grid(row=5, column=0, pady=(0, 18), sticky="n")
        self.board_canvas.bind("<Configure>", self.on_board_resize)
        self.board_canvas.bind("<Motion>", self.on_board_motion)
        self.board_canvas.bind("<Leave>", self.on_board_leave)
        self.board_canvas.bind("<Button-1>", self.on_board_click)

    def create_cells(self):
        self.draw_quantum_board()

    def on_board_resize(self, event):
        new_size = max(360, min(500, event.width))
        if abs(new_size - self.board_size) < 2:
            return
        self.board_size = new_size
        self.board_canvas.configure(width=new_size, height=new_size)
        self.cancel_animations()
        self.draw_quantum_board()

    def draw_quantum_board(self):
        self.clear_hover_effect()
        self.board_canvas.delete("all")
        self.tile_geometry = []
        self.tile_visuals = []
        self.circuit_items = []
        self.connection_map = [[] for _ in range(9)]
        self.draw_circuit_paths()
        self.draw_tiles()
        self.draw_static_symbols()
        self.restore_winning_effects()

    def restore_winning_effects(self):
        if not self.winning_cells or self.winning_player is None:
            return
        self.highlight_winning_cells(self.winning_cells, self.winning_player)
        self.draw_winning_line(self.winning_player, 1)

    def draw_circuit_paths(self):
        centers = self.calculate_tile_centers()
        for row in range(3):
            for column in range(2):
                left = row * 3 + column
                right = left + 1
                self.add_connection(left, right)
        for column in range(3):
            for row in range(2):
                top = row * 3 + column
                bottom = top + 3
                self.add_connection(top, bottom)

        for index, (x, y) in enumerate(centers):
            node = self.board_canvas.create_oval(
                x - 2,
                y - 2,
                x + 2,
                y + 2,
                fill=self.CIRCUIT,
                outline="",
            )
            self.circuit_items.append((index, node))

    def add_connection(self, start_index, end_index):
        centers = self.calculate_tile_centers()
        x1, y1 = centers[start_index]
        x2, y2 = centers[end_index]
        item = self.board_canvas.create_line(
            x1,
            y1,
            x2,
            y2,
            fill=self.CIRCUIT,
            width=2,
            capstyle=tk.ROUND,
        )
        self.connection_map[start_index].append(item)
        self.connection_map[end_index].append(item)
        self.circuit_items.append((start_index, item))

    def draw_tiles(self):
        tile_size = self.board_size * 0.215
        for index, (center_x, center_y) in enumerate(self.calculate_tile_centers()):
            is_core = index == 4
            visual = self.draw_tile(index, center_x, center_y, tile_size, is_core)
            self.tile_geometry.append((center_x, center_y, tile_size))
            self.tile_visuals.append(visual)

    def draw_tile(self, index, center_x, center_y, tile_size, is_core):
        outer = self.chamfered_polygon(
            center_x,
            center_y,
            tile_size,
            inset=0,
        )
        inner = self.chamfered_polygon(
            center_x,
            center_y,
            tile_size,
            inset=tile_size * 0.11,
        )
        core_radius = tile_size * (0.105 if is_core else 0.055)
        core = self.board_canvas.create_oval(
            center_x - core_radius,
            center_y - core_radius,
            center_x + core_radius,
            center_y + core_radius,
            fill=self.CYAN if is_core else self.CIRCUIT,
            outline=self.CYAN if is_core else self.CIRCUIT,
            width=1,
        )
        shape = self.board_canvas.create_polygon(
            outer,
            smooth=True,
            fill=self.TILE_CORE if is_core else self.TILE_BLUE,
            outline=self.CYAN if is_core else self.CIRCUIT,
            width=2 if is_core else 1,
        )
        inner_shape = self.board_canvas.create_polygon(
            inner,
            smooth=True,
            fill="",
            outline="#1D3155",
            width=1,
        )
        label = None
        if is_core:
            label = self.board_canvas.create_text(
                center_x,
                center_y + tile_size * 0.27,
                text="CORE",
                fill=self.CYAN,
                font=("Segoe UI", 7, "bold"),
            )
        return {
            "shape": shape,
            "inner": inner_shape,
            "core": core,
            "label": label,
            "outer_points": outer,
            "inner_points": inner,
            "center": (center_x, center_y),
            "size": tile_size,
        }

    def chamfered_polygon(self, center_x, center_y, tile_size, inset):
        half = tile_size / 2 - inset
        chamfer = half * 0.22
        x1 = center_x - half
        x2 = center_x + half
        y1 = center_y - half
        y2 = center_y + half
        return [
            x1 + chamfer,
            y1,
            x2 - chamfer,
            y1,
            x2,
            y1 + chamfer,
            x2,
            y2 - chamfer,
            x2 - chamfer,
            y2,
            x1 + chamfer,
            y2,
            x1,
            y2 - chamfer,
            x1,
            y1 + chamfer,
        ]

    def calculate_tile_centers(self):
        margin = self.board_size * 0.17
        usable = self.board_size - margin * 2
        step = usable / 2
        return [
            (margin + column * step, margin + row * step)
            for row in range(3)
            for column in range(3)
        ]

    def on_board_motion(self, event):
        index = self.get_tile_index(event.x, event.y)
        if index != self.hover_index:
            self.clear_hover_effect()
            if index is not None and self.board[index] == "" and not self.game_over:
                self.activate_hover(index)

    def on_board_leave(self, event=None):
        self.clear_hover_effect()

    def on_board_click(self, event):
        index = self.get_tile_index(event.x, event.y)
        if index is not None:
            self.player_move(index)

    def get_tile_index(self, x, y):
        for index, (center_x, center_y, tile_size) in enumerate(self.tile_geometry):
            if (
                abs(x - center_x) <= tile_size * 0.56
                and abs(y - center_y) <= tile_size * 0.56
            ):
                return index
        return None

    def activate_hover(self, index):
        self.hover_index = index
        center_x, center_y, tile_size = self.tile_geometry[index]
        ring_radius = tile_size * 0.58
        self.hover_ring = self.board_canvas.create_oval(
            center_x - ring_radius,
            center_y - ring_radius,
            center_x + ring_radius,
            center_y + ring_radius,
            outline=self.CYAN if self.current_players == "X" else self.VIOLET,
            width=2,
        )
        self.hover_pulse = self.board_canvas.create_oval(
            center_x - ring_radius * 0.82,
            center_y - ring_radius * 0.82,
            center_x + ring_radius * 0.82,
            center_y + ring_radius * 0.82,
            outline=self.CIRCUIT,
            width=1,
        )
        accent = self.CYAN if self.current_players == "X" else self.VIOLET
        for item in self.connection_map[index]:
            self.board_canvas.itemconfig(item, fill=accent, width=2)
        self.animate_tile_scale(index, 1.06, 0)
        self.animate_hover_pulse(index, 0)

    def animate_tile_scale(self, index, target_scale, step):
        if self.hover_index != index:
            return
        progress = min(step + 1, 8)
        scale = 1 + (target_scale - 1) * progress / 8
        visual = self.tile_visuals[index]
        center_x, center_y = visual["center"]
        self.scale_polygon(
            visual["shape"],
            visual["outer_points"],
            center_x,
            center_y,
            scale,
        )
        self.scale_polygon(
            visual["inner"],
            visual["inner_points"],
            center_x,
            center_y,
            scale,
        )
        if progress < 8:
            self.hover_scale_job = self.root.after(
                35,
                lambda: self.animate_tile_scale(index, target_scale, progress),
            )

    def scale_polygon(self, item, points, center_x, center_y, scale):
        scaled = []
        for point_index in range(0, len(points), 2):
            x = points[point_index]
            y = points[point_index + 1]
            scaled.append(center_x + (x - center_x) * scale)
            scaled.append(center_y + (y - center_y) * scale)
        self.board_canvas.coords(item, *scaled)

    def animate_hover_pulse(self, index, phase):
        if self.hover_index != index or self.hover_pulse is None:
            return
        center_x, center_y, tile_size = self.tile_geometry[index]
        radius = tile_size * (0.50 + (phase % 6) * 0.045)
        accent = self.CYAN if self.current_players == "X" else self.VIOLET
        self.board_canvas.coords(
            self.hover_pulse,
            center_x - radius,
            center_y - radius,
            center_x + radius,
            center_y + radius,
        )
        self.board_canvas.itemconfig(
            self.hover_pulse,
            outline=accent if phase % 2 == 0 else self.CIRCUIT,
        )
        self.hover_job = self.root.after(
            85,
            lambda: self.animate_hover_pulse(index, phase + 1),
        )

    def clear_hover_effect(self):
        if self.hover_job is not None:
            self.root.after_cancel(self.hover_job)
            self.hover_job = None
        if self.hover_scale_job is not None:
            self.root.after_cancel(self.hover_scale_job)
            self.hover_scale_job = None
        if self.hover_ring is not None:
            self.board_canvas.delete(self.hover_ring)
            self.hover_ring = None
        if self.hover_pulse is None:
            self.hover_index = None
        elif self.hover_pulse is not None:
            self.board_canvas.delete(self.hover_pulse)
            self.hover_pulse = None
            self.hover_index = None
        for item in [item for items in self.connection_map for item in items]:
            self.board_canvas.itemconfig(item, fill=self.CIRCUIT, width=2)
        if self.tile_visuals:
            for visual in self.tile_visuals:
                self.board_canvas.coords(visual["shape"], *visual["outer_points"])
                self.board_canvas.coords(visual["inner"], *visual["inner_points"])

    def draw_static_symbols(self):
        for index, player in enumerate(self.board):
            if player:
                self.draw_symbol_static(index, player)

    def draw_symbol_static(self, index, player):
        center_x, center_y, tile_size = self.tile_geometry[index]
        accent = self.CYAN if player == "X" else self.VIOLET
        symbol = self.symbol_items[index]
        if symbol is not None:
            for item in symbol:
                self.board_canvas.delete(item)
        symbol_items = []
        if player == "X":
            radius = tile_size * 0.24
            symbol_items.append(
                self.board_canvas.create_line(
                    center_x - radius,
                    center_y - radius,
                    center_x + radius,
                    center_y + radius,
                    fill=accent,
                    width=5,
                    capstyle=tk.ROUND,
                )
            )
            symbol_items.append(
                self.board_canvas.create_line(
                    center_x + radius,
                    center_y - radius,
                    center_x - radius,
                    center_y + radius,
                    fill=accent,
                    width=5,
                    capstyle=tk.ROUND,
                )
            )
        else:
            radius = tile_size * 0.25
            symbol_items.append(
                self.board_canvas.create_oval(
                    center_x - radius,
                    center_y - radius,
                    center_x + radius,
                    center_y + radius,
                    outline=accent,
                    width=5,
                )
            )
        self.symbol_items[index] = symbol_items

    def animate_symbol(self, index, player):
        center_x, center_y, tile_size = self.tile_geometry[index]
        accent = self.CYAN if player == "X" else self.VIOLET
        self.ripple_items[index] = self.board_canvas.create_oval(
            center_x - 2,
            center_y - 2,
            center_x + 2,
            center_y + 2,
            outline=accent,
            width=2,
        )
        if player == "X":
            radius = tile_size * 0.24
            items = [
                self.board_canvas.create_line(
                    center_x,
                    center_y,
                    center_x,
                    center_y,
                    fill=accent,
                    width=5,
                    capstyle=tk.ROUND,
                ),
                self.board_canvas.create_line(
                    center_x,
                    center_y,
                    center_x,
                    center_y,
                    fill=accent,
                    width=5,
                    capstyle=tk.ROUND,
                ),
            ]
        else:
            radius = tile_size * 0.25
            items = [
                self.board_canvas.create_oval(
                    center_x,
                    center_y,
                    center_x,
                    center_y,
                    outline=accent,
                    width=5,
                )
            ]
        self.symbol_items[index] = items
        self.animate_symbol_frame(index, player, radius, 0)

    def animate_symbol_frame(self, index, player, radius, step):
        if index >= len(self.tile_geometry):
            return
        center_x, center_y, _ = self.tile_geometry[index]
        progress = min(step + 1, 8)
        current_radius = radius * progress / 8
        items = self.symbol_items[index]
        accent = self.CYAN if player == "X" else self.VIOLET
        if player == "X":
            self.board_canvas.coords(
                items[0],
                center_x - current_radius,
                center_y - current_radius,
                center_x + current_radius,
                center_y + current_radius,
            )
            self.board_canvas.coords(
                items[1],
                center_x + current_radius,
                center_y - current_radius,
                center_x - current_radius,
                center_y + current_radius,
            )
        else:
            self.board_canvas.coords(
                items[0],
                center_x - current_radius,
                center_y - current_radius,
                center_x + current_radius,
                center_y + current_radius,
            )
        ripple = self.ripple_items[index]
        ripple_radius = radius * (0.75 + progress * 0.12)
        self.board_canvas.coords(
            ripple,
            center_x - ripple_radius,
            center_y - ripple_radius,
            center_x + ripple_radius,
            center_y + ripple_radius,
        )
        self.board_canvas.itemconfig(ripple, outline=accent)
        if progress < 8:
            job = self.root.after(
                35,
                lambda: self.animate_symbol_frame(index, player, radius, progress),
            )
            self.animation_jobs.add(job)
        else:
            if ripple is not None:
                self.board_canvas.delete(ripple)
                self.ripple_items[index] = None

    def highlight_winning_cells(self, winning_cells, player):
        accent = self.CYAN if player == "X" else self.VIOLET
        for index, visual in enumerate(self.tile_visuals):
            if index not in winning_cells:
                self.board_canvas.itemconfig(
                    visual["shape"],
                    fill="#050711",
                    outline="#161D32",
                    width=1,
                )
                self.board_canvas.itemconfig(
                    visual["inner"],
                    outline="#10182B",
                    width=1,
                )
                self.board_canvas.itemconfig(
                    visual["core"],
                    fill="#10182B",
                    outline="#10182B",
                )
        for index in winning_cells:
            visual = self.tile_visuals[index]
            self.board_canvas.itemconfig(
                visual["shape"],
                outline=accent,
                width=4,
            )
            self.board_canvas.itemconfig(
                visual["inner"],
                outline=accent,
                width=2,
            )
            self.board_canvas.itemconfig(
                visual["core"],
                fill=accent,
                outline=accent,
            )

    def animate_winning_line(self, player):
        self.winning_player = player
        self.winning_cells = self.get_winning_cells()
        self.highlight_winning_cells(self.winning_cells, player)
        self.draw_winning_line(player, 0)
        self.animate_winning_line_frame(player, 0)

    def draw_winning_line(self, player, progress):
        for item in self.winning_line_items:
            self.board_canvas.delete(item)
        self.winning_line_items = []

        if not self.winning_cells:
            return
        start_index, _, end_index = self.winning_cells
        start_x, start_y, _ = self.tile_geometry[start_index]
        end_x, end_y, _ = self.tile_geometry[end_index]
        current_x, current_y = line_endpoint(
            (start_x, start_y),
            (end_x, end_y),
            progress,
        )
        accent = self.CYAN if player == "X" else self.VIOLET
        glow = "#0B6A78" if player == "X" else "#3B1F66"

        glow_item = self.board_canvas.create_line(
            start_x,
            start_y,
            current_x,
            current_y,
            fill=glow,
            width=14,
            capstyle=tk.ROUND,
        )
        beam_item = self.board_canvas.create_line(
            start_x,
            start_y,
            current_x,
            current_y,
            fill=accent,
            width=8,
            capstyle=tk.ROUND,
        )
        core_item = self.board_canvas.create_line(
            start_x,
            start_y,
            current_x,
            current_y,
            fill=self.WHITE,
            width=2,
            capstyle=tk.ROUND,
        )
        self.winning_line_items = [glow_item, beam_item, core_item]

    def animate_winning_line_frame(self, player, step):
        progress = min(step + 1, 12) / 12
        self.draw_winning_line(player, progress)
        if step + 1 < 12:
            job = self.root.after(
                45,
                lambda: self.animate_winning_line_frame(player, step + 1),
            )
            self.animation_jobs.add(job)
        else:
            self.create_energy_burst(player)

    def animate_draw_experience(self):
        for item in self.draw_effect_items:
            self.board_canvas.delete(item)
        self.draw_effect_items = []
        center_x = self.board_size / 2
        center_y = self.board_size / 2
        for offset in (0, 10, 20):
            item = self.board_canvas.create_oval(
                center_x - offset,
                center_y - offset,
                center_x + offset,
                center_y + offset,
                outline=self.CYAN if offset != 10 else self.VIOLET,
                width=2,
            )
            self.draw_effect_items.append(item)
        self.animate_draw_frame(center_x, center_y, 0)

    def animate_draw_frame(self, center_x, center_y, step):
        progress = step + 1
        for item_index, item in enumerate(self.draw_effect_items):
            radius = 18 + progress * 5 + item_index * 8
            accent = self.CYAN if item_index != 1 else self.VIOLET
            self.board_canvas.coords(
                item,
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
            )
            self.board_canvas.itemconfig(item, outline=accent)
        if progress < 10:
            job = self.root.after(
                55,
                lambda: self.animate_draw_frame(center_x, center_y, progress),
            )
            self.animation_jobs.add(job)
        else:
            for item in self.draw_effect_items:
                self.board_canvas.delete(item)
            self.draw_effect_items = []

    def create_energy_burst(self, player):
        if not self.winning_cells:
            return
        end_index = self.winning_cells[-1]
        center_x, center_y, tile_size = self.tile_geometry[end_index]
        accent = self.CYAN if player == "X" else self.VIOLET
        burst_items = [
            self.board_canvas.create_oval(
                center_x - 8,
                center_y - 8,
                center_x + 8,
                center_y + 8,
                outline=accent,
                width=2,
            ),
            self.board_canvas.create_oval(
                center_x - 4,
                center_y - 4,
                center_x + 4,
                center_y + 4,
                outline=self.WHITE,
                width=2,
            ),
        ]
        self.animate_energy_burst(burst_items, center_x, center_y, tile_size, 0)

    def animate_energy_burst(self, items, center_x, center_y, tile_size, step):
        progress = step + 1
        radius = tile_size * (0.10 + progress * 0.045)
        for item in items:
            self.board_canvas.coords(
                item,
                center_x - radius,
                center_y - radius,
                center_x + radius,
                center_y + radius,
            )
        if progress < 8:
            job = self.root.after(
                40,
                lambda: self.animate_energy_burst(
                    items,
                    center_x,
                    center_y,
                    tile_size,
                    progress,
                ),
            )
            self.animation_jobs.add(job)
        else:
            for item in items:
                self.board_canvas.delete(item)

    def cancel_animations(self):
        for job in self.animation_jobs:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
        self.animation_jobs.clear()
        if self.hover_job is not None:
            self.root.after_cancel(self.hover_job)
            self.hover_job = None
        if self.hover_scale_job is not None:
            self.root.after_cancel(self.hover_scale_job)
            self.hover_scale_job = None

    def create_scoreboard(self):
        panel = tk.Frame(
            self.main_frame,
            bg=self.PANEL,
            highlightbackground=self.PANEL_BORDER,
            highlightcolor=self.PANEL_BORDER,
            highlightthickness=1,
            padx=14,
            pady=12,
        )
        panel.grid(in_=self.side_panel, row=0, column=0, sticky="ew", pady=(0, 16))

        heading = tk.Label(
            panel,
            text="MATCH SCORE",
            font=("Segoe UI", 9, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        heading.grid(row=0, column=0, columnspan=4, pady=(0, 8))

        for column in range(4):
            panel.grid_columnconfigure(column, weight=1)

        self.score_x_label = self.create_score_item(panel, 0, "X WINS", self.CYAN)
        self.score_o_label = self.create_score_item(panel, 1, "O WINS", self.VIOLET)
        self.score_draw_label = self.create_score_item(panel, 2, "DRAWS", self.MUTED)
        self.score_total_label = self.create_score_item(panel, 3, "TOTAL", self.TEXT)
        self.score_x_percentage_label = self.create_score_item(
            panel,
            0,
            "X WIN RATE",
            self.CYAN,
            row=2,
        )
        self.score_o_percentage_label = self.create_score_item(
            panel,
            1,
            "O / CORE RATE",
            self.VIOLET,
            row=2,
        )
        self.score_draw_percentage_label = self.create_score_item(
            panel,
            2,
            "DRAW RATE",
            self.MUTED,
            row=2,
        )
        self.score_mode_label = self.create_score_item(
            panel,
            3,
            "MODE",
            self.TEXT,
            row=2,
        )
        self.score_streak_label = tk.Label(
            panel,
            text="CURRENT STREAK: NONE",
            font=("Segoe UI", 8, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        self.score_streak_label.grid(
            row=3,
            column=0,
            columnspan=2,
            pady=(8, 0),
            sticky="ew",
        )
        self.score_longest_label = tk.Label(
            panel,
            text="LONGEST STREAK: NONE",
            font=("Segoe UI", 8, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        self.score_longest_label.grid(
            row=3,
            column=2,
            columnspan=2,
            pady=(8, 0),
            sticky="ew",
        )
        self.update_scoreboard()

    def create_score_item(self, panel, column, label, accent, row=1):
        container = tk.Frame(panel, bg=self.PANEL)
        container.grid(row=row, column=column, padx=5, pady=(4, 0), sticky="ew")

        heading_label = tk.Label(
            container,
            text=label,
            font=("Segoe UI", 8, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        heading_label.pack()
        if label == "O WINS":
            self.score_o_heading_label = heading_label

        value = tk.Label(
            container,
            text="0",
            font=("Segoe UI", 18, "bold"),
            bg=self.PANEL,
            fg=accent,
        )
        value.pack()
        return value

    def create_actions(self):
        actions = tk.Frame(self.main_frame, bg=self.MIDNIGHT)
        self.actions_frame = actions
        actions.grid(in_=self.side_panel, row=1, column=0, sticky="ew")
        actions.grid_columnconfigure(0, weight=1)
        actions.grid_columnconfigure(1, weight=1)

        new_game = tk.Button(
            actions,
            text="NEW GAME",
            font=("Segoe UI", 10, "bold"),
            bg=self.CYAN,
            fg=self.MIDNIGHT,
            activebackground="#67E8F9",
            activeforeground=self.MIDNIGHT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.request_new_game,
            padx=18,
            pady=11,
        )
        new_game.grid(row=0, column=0, padx=(0, 7), sticky="ew")

        reset_scores = tk.Button(
            actions,
            text="RESET SCORE",
            font=("Segoe UI", 10, "bold"),
            bg=self.PANEL_LIGHT,
            fg=self.TEXT,
            activebackground=self.PANEL_BORDER,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.reset_scores,
            padx=18,
            pady=11,
        )
        reset_scores.grid(row=0, column=1, padx=(7, 0), sticky="ew")

        change_mode = tk.Button(
            actions,
            text="MAIN MENU",
            font=("Segoe UI", 9, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
            activebackground=self.PANEL,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.request_main_menu,
            padx=18,
            pady=9,
        )
        change_mode.grid(row=1, column=0, columnspan=2, pady=(12, 0), sticky="ew")

        self.sound_button = tk.Button(
            actions,
            text="SOUND: ON",
            font=("Segoe UI", 8, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
            activebackground=self.PANEL,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.toggle_sound,
            pady=7,
        )
        self.sound_button.grid(row=2, column=0, columnspan=2, pady=(8, 0), sticky="ew")

        self.career_button = tk.Button(
            actions,
            text="NEXUS CAREER STATS",
            font=("Segoe UI", 8, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
            activebackground=self.PANEL,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.open_career_stats,
            pady=7,
        )
        self.career_button.grid(row=3, column=0, columnspan=2, pady=(6, 0), sticky="ew")

        self.add_hover_effect(new_game, self.CYAN, "#67E8F9")
        self.add_hover_effect(reset_scores, self.PANEL_LIGHT, self.PANEL_BORDER)
        self.add_hover_effect(change_mode, self.MIDNIGHT, self.PANEL)
        self.add_hover_effect(self.sound_button, self.MIDNIGHT, self.PANEL)
        self.add_hover_effect(self.career_button, self.MIDNIGHT, self.PANEL)

    def create_event_stream(self):
        panel = tk.Frame(
            self.main_frame,
            bg=self.PANEL,
            highlightthickness=1,
            highlightbackground="#252525",
            highlightcolor="#252525",
            padx=12,
            pady=10,
        )
        panel.grid(in_=self.side_panel, row=2, column=0, sticky="ew", pady=(12, 0))
        tk.Label(
            panel,
            text="MATCH EVENT STREAM",
            font=self.FONT_MONO,
            bg=self.PANEL,
            fg=self.MUTED,
            anchor="w",
        ).pack(fill="x")
        self.event_stream_widget = tk.Frame(panel, bg=self.PANEL)
        self.event_stream_widget.pack(fill="x", pady=(8, 0))

    def log_event(self, description, status="PASS"):
        self.event_sequence += 1
        elapsed = 0
        if self.match_started_at is not None:
            elapsed = max(
                0,
                int((time.monotonic() - self.match_started_at) * 1000),
            )
        event = (self.event_sequence, description, elapsed, status)
        self.event_stream.append(event)
        self.event_stream = self.event_stream[-6:]
        self.render_event_stream()

    def render_event_stream(self):
        if self.event_stream_widget is None:
            return
        for child in self.event_stream_widget.winfo_children():
            child.destroy()
        for event_id, description, elapsed, status in reversed(self.event_stream):
            row = tk.Frame(self.event_stream_widget, bg=self.PANEL)
            row.pack(fill="x", pady=1)
            tk.Label(
                row,
                text=f"{event_id:03d}",
                font=self.FONT_MONO,
                bg=self.PANEL,
                fg=self.CYAN,
                width=5,
                anchor="w",
            ).pack(side="left")
            tk.Label(
                row,
                text=description,
                font=self.FONT_MONO,
                bg=self.PANEL,
                fg=self.WHITE,
                anchor="w",
            ).pack(side="left", fill="x", expand=True)
            tk.Label(
                row,
                text=f"+{elapsed}ms",
                font=self.FONT_MONO,
                bg=self.PANEL,
                fg=self.MUTED,
                anchor="e",
            ).pack(side="left", padx=(8, 8))
            tk.Label(
                row,
                text=status,
                font=self.FONT_MONO,
                bg=self.PANEL,
                fg=self.SUCCESS if status == "PASS" else self.MUTED,
                anchor="e",
            ).pack(side="left")

    def create_landing_screen(self):
        self.landing_screen = tk.Canvas(
            self.main_frame,
            bg="#0B1215",
            highlightthickness=0,
            bd=0,
        )
        self.landing_screen.grid(
            row=0,
            column=0,
            columnspan=2,
            rowspan=9,
            sticky="nsew",
        )
        self.landing_screen.bind("<Configure>", self.on_landing_resize)

        header = tk.Frame(self.landing_screen, bg="#0B1215")
        header.grid_columnconfigure(1, weight=1)
        tk.Label(
            header,
            text="NEXUS",
            font=("Inter Display", 16, "normal"),
            bg="#0B1215",
            fg=self.WHITE,
        ).grid(row=0, column=0, sticky="w")
        nav = tk.Frame(header, bg="#0B1215")
        nav.grid(row=0, column=1)
        for label in ("PLAY", "STATISTICS", "HOW TO PLAY", "ABOUT"):
            command = self.open_career_stats if label == "STATISTICS" else self.show_mode_selection
            tk.Button(
                nav,
                text=label,
                font=self.FONT_MONO,
                bg="#0B1215",
                fg=self.MUTED,
                activebackground=self.PANEL,
                activeforeground=self.WHITE,
                relief="flat",
                bd=0,
                cursor="hand2",
                command=command,
                padx=12,
                pady=8,
            ).pack(side="left")
        tk.Button(
            header,
            text="START PLAYING ↗",
            font=self.FONT_MONO,
            bg=self.WHITE,
            fg="#121212",
            activebackground="#E5E5E5",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.show_mode_selection,
            padx=18,
            pady=9,
        ).grid(row=0, column=2, sticky="e")

        hero = tk.Frame(self.landing_screen, bg="#0B1215")
        hero.grid_columnconfigure(0, weight=1)
        tk.Label(
            hero,
            text="Nine cells.\nInfinite possibilities.",
            font=("Inter Display", 48, "normal"),
            bg="#0B1215",
            fg=self.WHITE,
            justify="left",
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            hero,
            text="Challenge your strategy. Outsmart your opponent.\nEnter the Quantum Arena.",
            font=("Geist Mono", 10, "normal"),
            bg="#0B1215",
            fg=self.MUTED,
            justify="left",
            anchor="w",
        ).grid(row=1, column=0, pady=(18, 26), sticky="w")
        actions = tk.Frame(hero, bg="#0B1215")
        actions.grid(row=2, column=0, sticky="w")
        primary = tk.Button(
            actions,
            text="START PLAYING ↗",
            font=self.FONT_MONO,
            bg=self.WHITE,
            fg="#121212",
            activebackground="#E5E5E5",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.show_mode_selection,
            padx=24,
            pady=12,
        )
        primary.grid(row=0, column=0, padx=(0, 10))
        secondary = tk.Button(
            actions,
            text="EXPLORE NEXUS",
            font=self.FONT_MONO,
            bg="#0B1215",
            fg=self.WHITE,
            activebackground=self.PANEL,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.show_mode_selection,
            padx=24,
            pady=12,
            highlightthickness=1,
            highlightbackground="#252525",
            highlightcolor="#252525",
        )
        secondary.grid(row=0, column=1)
        self.add_hover_effect(primary, self.WHITE, "#E5E5E5")
        self.add_hover_effect(secondary, "#0B1215", self.PANEL)

        self.landing_header_window = self.landing_screen.create_window(
            28,
            24,
            window=header,
            anchor="nw",
        )
        self.landing_hero_window = self.landing_screen.create_window(
            64,
            210,
            window=hero,
            anchor="nw",
        )
        self.draw_ascii_tree()
        self.schedule_ascii_shimmer()
        self.schedule_ascii_particles()

    def on_landing_resize(self, event):
        self.landing_screen.delete("background")
        self.landing_screen.delete("tree")
        self.landing_screen.delete("particles")
        self.ascii_tree_items = []
        self.ascii_particles = []
        width = max(event.width, 700)
        height = max(event.height, 560)
        self.landing_screen.itemconfigure(
            self.landing_header_window,
            width=max(width - 56, 680),
        )
        self.landing_screen.itemconfigure(
            self.landing_hero_window,
            width=min(520, width * 0.48),
        )
        self.draw_landing_background(width, height)
        self.draw_ascii_tree(width, height)
        self.draw_ascii_particles(width, height)

    def draw_landing_background(self, width, height):
        for row in range(0, height, 5):
            ratio = row / max(height, 1)
            red = int(11 + ratio * 5)
            green = int(18 + ratio * 9)
            blue = int(21 + ratio * 11)
            color = f"#{red:02x}{green:02x}{blue:02x}"
            self.landing_screen.create_rectangle(
                0,
                row,
                width,
                row + 6,
                fill=color,
                outline=color,
                tags=("background",),
            )
        for index in range(7):
            radius = 180 + index * 70
            alpha_fill = "#07131A" if index % 2 else "#081419"
            self.landing_screen.create_oval(
                width * 0.72 - radius,
                height * 0.48 - radius,
                width * 0.72 + radius,
                height * 0.48 + radius,
                fill=alpha_fill,
                outline="",
                tags=("background",),
            )

    def draw_ascii_tree(self, width=None, height=None):
        width = width or max(self.landing_screen.winfo_width(), 700)
        height = height or max(self.landing_screen.winfo_height(), 560)
        rng = random.Random(9137)
        self.landing_screen.delete("tree")
        self.ascii_tree_items = []

        root_x = width * 0.72
        root_y = height * 0.88
        trunk_width = max(width * 0.055, 42)
        for depth in range(30):
            ratio = depth / 29
            y = height * 0.78 - ratio * height * 0.47
            spread = trunk_width * (1 - ratio * 0.72)
            density = max(2, int(8 - ratio * 3))
            for offset in range(-density, density + 1):
                x = root_x + offset * spread / max(density, 1)
                sway = math.sin(depth * 0.7) * width * 0.018
                x += sway * (1 - ratio)
                char = rng.choice("#@SXx0+:")
                color = self.ascii_tree_color(ratio, rng)
                item = self.landing_screen.create_text(
                    x,
                    y,
                    text=char,
                    fill=color,
                    font=("Consolas", max(7, int(12 - ratio * 3)), "bold"),
                    tags=("tree",),
                )
                self.ascii_tree_items.append(item)

        branches = (
            (-1.0, 0.78, 0.42),
            (-0.68, 0.68, 0.54),
            (-0.34, 0.56, 0.60),
            (0.34, 0.56, 0.60),
            (0.68, 0.68, 0.54),
            (1.0, 0.78, 0.42),
        )
        for branch_index, (direction, start_ratio, reach) in enumerate(branches):
            for depth in range(14):
                ratio = depth / 13
                y = height * (0.68 - ratio * 0.22)
                x = root_x + direction * width * 0.09 * ratio
                x += math.sin(ratio * 4 + branch_index) * width * 0.035
                if rng.random() < 0.18:
                    continue
                for cluster in range(2):
                    cx = x + (cluster - 0.5) * width * 0.018
                    char = rng.choice("@#$SXx8+:")
                    item = self.landing_screen.create_text(
                        cx,
                        y + rng.uniform(-12, 12),
                        text=char,
                        fill=self.ascii_tree_color(
                            0.35 + ratio * 0.45,
                            rng,
                        ),
                        font=("Consolas", rng.choice((8, 9, 10, 11)), "bold"),
                        tags=("tree",),
                    )
                    self.ascii_tree_items.append(item)

        canopy_x = root_x
        canopy_y = height * 0.32
        canopy_radius_x = width * 0.22
        canopy_radius_y = height * 0.24
        for row in range(-18, 19):
            for column in range(-24, 25):
                normalized_x = column / 24
                normalized_y = row / 18
                ellipse = normalized_x ** 2 + normalized_y ** 2
                if ellipse > 1.05:
                    continue
                organic = abs(math.sin(column * 0.82 + row * 0.37))
                if rng.random() > 0.72 + organic * 0.18:
                    continue
                x = canopy_x + normalized_x * canopy_radius_x
                y = canopy_y + normalized_y * canopy_radius_y
                x += math.sin(normalized_y * 5 + normalized_x * 3) * 18
                y += math.cos(normalized_x * 4) * 11
                density = max(0.2, 1 - ellipse)
                char = rng.choice("@#$SXx8+:" if density > 0.55 else "SXx0+:")
                color = self.ascii_tree_color(0.12 + density * 0.35, rng)
                item = self.landing_screen.create_text(
                    x,
                    y,
                    text=char,
                    fill=color,
                    font=("Consolas", rng.choice((7, 8, 9, 10)), "bold"),
                    tags=("tree",),
                )
                self.ascii_tree_items.append(item)

        for depth in range(14):
            y = root_y + depth * 4
            for offset in range(-24, 25):
                if rng.random() > 0.18:
                    continue
                x = root_x + offset * 4.2 + math.sin(depth * 0.8) * 10
                item = self.landing_screen.create_text(
                    x,
                    y,
                    text=rng.choice("SXx0+:"),
                    fill=rng.choice(("#22D3EE", "#0EA5E9", "#1E3A5F")),
                    font=("Consolas", rng.choice((7, 8, 9)), "bold"),
                    tags=("tree",),
                )
                self.ascii_tree_items.append(item)

    def ascii_tree_color(self, ratio, rng):
        palette = (
            "#FFF3E2",
            "#FFB26B",
            "#FF7B54",
            "#22D3EE",
            "#0EA5E9",
            "#1E3A5F",
        )
        if ratio < 0.32:
            return rng.choice(palette[:3])
        if ratio < 0.58:
            return rng.choice(palette[1:5])
        return rng.choice(palette[3:])

    def draw_ascii_particles(self, width=None, height=None):
        width = width or max(self.landing_screen.winfo_width(), 700)
        height = height or max(self.landing_screen.winfo_height(), 560)
        self.landing_screen.delete("particles")
        self.ascii_particles = []
        rng = random.Random(431)
        for _ in range(28):
            x = rng.uniform(width * 0.48, width * 0.98)
            y = rng.uniform(height * 0.12, height * 0.9)
            item = self.landing_screen.create_text(
                x,
                y,
                text=rng.choice(".:+"),
                fill=rng.choice(("#22D3EE", "#0EA5E9", "#FF7B54")),
                font=("Consolas", rng.choice((7, 8, 9)), "normal"),
                tags=("particles",),
            )
            self.ascii_particles.append((item, x, y, rng.uniform(0.15, 0.45)))

    def schedule_ascii_shimmer(self):
        if self.ascii_shimmer_job is not None:
            return
        self.ascii_shimmer_job = self.root.after(220, self.animate_ascii_shimmer)

    def animate_ascii_shimmer(self):
        self.ascii_shimmer_job = None
        if not self.landing_screen.winfo_exists():
            return
        if self.landing_screen.winfo_manager() != "grid":
            return
        for item in self.ascii_tree_items:
            if random.random() < 0.025:
                current = self.landing_screen.itemcget(item, "fill")
                bright = "#FFF3E2" if current != "#FFF3E2" else "#22D3EE"
                self.landing_screen.itemconfig(item, fill=bright)
        self.schedule_ascii_shimmer()

    def schedule_ascii_particles(self):
        if self.ascii_particle_job is not None:
            return
        self.ascii_particle_job = self.root.after(90, self.animate_ascii_particles)

    def animate_ascii_particles(self):
        self.ascii_particle_job = None
        if not self.landing_screen.winfo_exists():
            return
        if self.landing_screen.winfo_manager() != "grid":
            return
        for item, x, y, speed in self.ascii_particles:
            y -= speed
            if y < 40:
                y = self.landing_screen.winfo_height() * 0.9
            self.landing_screen.coords(item, x, y)
        self.schedule_ascii_particles()

    def create_mode_selection(self):
        self.mode_selection = tk.Frame(
            self.main_frame,
            bg=self.MIDNIGHT,
            padx=30,
            pady=20,
        )
        self.mode_selection.grid(
            row=0,
            column=0,
            columnspan=2,
            rowspan=9,
            sticky="nsew",
        )
        self.mode_selection.grid_remove()
        self.mode_selection.grid_columnconfigure(0, weight=1)
        self.mode_card_widgets = {}
        self.mode_card_accents = {}

        tk.Label(
            self.mode_selection,
            text="NEXUS",
            font=("Segoe UI", 12, "bold"),
            bg=self.MIDNIGHT,
            fg=self.CYAN,
        ).grid(row=0, column=0, pady=(18, 6))
        tk.Label(
            self.mode_selection,
            text="CHOOSE YOUR BATTLE",
            font=("Segoe UI", 24, "bold"),
            bg=self.MIDNIGHT,
            fg=self.TEXT,
        ).grid(row=1, column=0, pady=(0, 6))
        tk.Label(
            self.mode_selection,
            text="SELECT A GAME MODE TO ENTER THE QUANTUM ARENA",
            font=("Segoe UI", 9, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
        ).grid(row=2, column=0, pady=(0, 20))

        pvp_card = self.create_mode_card(
            row=3,
            title="PLAYER VS PLAYER",
            description="LOCAL DUEL  /  X AGAINST O",
            accent=self.CYAN,
            mode="pvp",
        )
        pvc_card = self.create_mode_card(
            row=4,
            title="PLAYER VS COMPUTER",
            description="YOU ARE X  /  NEXUS AI IS O",
            accent=self.VIOLET,
            mode="pvc",
        )
        pvp_card.grid(pady=(0, 12))
        pvc_card.grid(pady=(0, 0))

        tk.Label(
            self.mode_selection,
            text="CUSTOM PLAYER NAMES",
            font=("Segoe UI", 9, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
        ).grid(row=5, column=0, pady=(18, 8))

        name_fields = tk.Frame(self.mode_selection, bg=self.MIDNIGHT)
        name_fields.grid(row=6, column=0, sticky="ew")
        name_fields.grid_columnconfigure(0, weight=1)
        name_fields.grid_columnconfigure(1, weight=1)

        tk.Label(
            name_fields,
            text="PLAYER X / HUMAN",
            font=("Segoe UI", 8, "bold"),
            bg=self.MIDNIGHT,
            fg=self.CYAN,
        ).grid(row=0, column=0, sticky="w", padx=(0, 8))
        tk.Label(
            name_fields,
            text="PLAYER O / COMPUTER",
            font=("Segoe UI", 8, "bold"),
            bg=self.MIDNIGHT,
            fg=self.VIOLET,
        ).grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.player_x_entry = tk.Entry(
            name_fields,
            font=("Segoe UI", 10),
            bg=self.PANEL,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground="#252525",
            highlightcolor=self.CYAN,
        )
        self.player_x_entry.insert(0, self.player_x_name)
        self.player_x_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=(0, 8),
            pady=(6, 0),
            ipady=8,
        )

        self.player_o_entry = tk.Entry(
            name_fields,
            font=("Segoe UI", 10),
            bg=self.PANEL,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground="#252525",
            highlightcolor=self.VIOLET,
        )
        self.player_o_entry.insert(0, self.player_o_name)
        self.player_o_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=(6, 0),
            ipady=8,
        )
        self.player_x_entry.bind(
            "<FocusIn>",
            lambda event: self.player_x_entry.config(
                highlightbackground=self.CYAN,
                highlightcolor=self.CYAN,
            ),
        )
        self.player_x_entry.bind(
            "<FocusOut>",
            lambda event: self.player_x_entry.config(
                highlightbackground="#252525",
                highlightcolor="#252525",
            ),
        )
        self.player_o_entry.bind(
            "<FocusIn>",
            lambda event: self.player_o_entry.config(
                highlightbackground=self.VIOLET,
                highlightcolor=self.VIOLET,
            ),
        )
        self.player_o_entry.bind(
            "<FocusOut>",
            lambda event: self.player_o_entry.config(
                highlightbackground="#252525",
                highlightcolor="#252525",
            ),
        )

        self.initialize_button = tk.Button(
            self.mode_selection,
            text="INITIALIZE BATTLE →",
            font=("Segoe UI", 11, "bold"),
            bg=self.WHITE,
            fg="#121212",
            activebackground="#E5E5E5",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.initialize_battle,
            padx=18,
            pady=13,
        )
        self.initialize_button.grid(
            row=7,
            column=0,
            sticky="ew",
            pady=(18, 6),
        )
        self.initialization_status_label = tk.Label(
            self.mode_selection,
            text="",
            font=("Segoe UI", 8, "bold"),
            bg=self.MIDNIGHT,
            fg=self.MUTED,
        )
        self.initialization_status_label.grid(row=8, column=0)
        self.select_mode_card("pvp")
        self.mode_selection.tkraise()
        self.root.after_idle(self.mode_selection.tkraise)

    def create_mode_card(self, row, title, description, accent, mode):
        card = tk.Button(
            self.mode_selection,
            text=f"{title}\n{description}",
            font=("Segoe UI", 11, "bold"),
            bg="#161729",
            fg=self.TEXT,
            activebackground="#1C1E35",
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground="#2C2E48",
            highlightcolor="#2C2E48",
            cursor="hand2",
            command=lambda: self.select_mode_card(mode),
            padx=26,
            pady=16,
        )
        card.grid(row=row, column=0, sticky="ew")
        card.bind(
            "<Enter>",
            lambda event: self.on_mode_card_hover(card, accent, True),
        )
        card.bind(
            "<Leave>",
            lambda event: self.on_mode_card_hover(card, accent, False),
        )
        self.mode_card_widgets[mode] = card
        self.mode_card_accents[mode] = accent
        return card

    def select_mode_card(self, mode):
        self.selected_mode = mode
        for card_mode, card in self.mode_card_widgets.items():
            accent = self.mode_card_accents[card_mode]
            selected = card_mode == mode
            card.config(
                bg="#1C1E35" if selected else "#161729",
                highlightbackground=accent if selected else "#2C2E48",
                highlightcolor=accent if selected else "#2C2E48",
                highlightthickness=2 if selected else 1,
            )

    def on_mode_card_hover(self, card, accent, entering):
        selected = card is self.mode_card_widgets.get(self.selected_mode)
        self.animate_button_color(
            card,
            "#1C1E35" if entering or selected else "#161729",
        )
        card.config(
            highlightbackground=accent if entering or selected else "#2C2E48",
            highlightcolor=accent if entering or selected else "#2C2E48",
            highlightthickness=2 if entering or selected else 1,
        )

    def initialize_battle(self):
        if self.initializing:
            return
        self.game_mode = self.selected_mode
        self.apply_player_names()
        self.initializing = True
        self.initialize_button.config(state="disabled")
        self.initialization_status_label.config(
            text="INITIALIZING QUANTUM ARENA...",
            fg=self.CYAN if self.selected_mode == "pvp" else self.VIOLET,
        )
        self.initialization_job = self.root.after(
            140,
            lambda: self.start_selected_game_mode(self.selected_mode),
        )

    def start_selected_game_mode(self, mode):
        self.initialization_job = None
        self.initializing = False
        self.game_mode = mode
        self.scores = self.scores_by_mode[mode]
        self.ai_thinking = False
        self.match_started_at = time.monotonic()
        self.event_sequence = 0
        self.event_stream = []
        self.log_event("MATCH_INITIALIZED", "PASS")
        self.update_player_identity()
        self.update_scoreboard()
        self.landing_screen.grid_remove()
        self.mode_selection.grid_remove()
        active_name = self.get_player_name("X")
        self.status_label.config(
            text="PLAYER X'S TURN",
            fg=self.CYAN,
        )
        self.active_player_label.config(
            text=f"ACTIVE: {active_name}",
            fg=self.CYAN,
        )
        self.initialize_button.config(state="normal")
        self.initialization_status_label.config(text="")
        self.root.after(120, lambda: self.board_canvas.focus_set())

    def select_game_mode(self, mode):
        self.selected_mode = mode
        self.select_mode_card(mode)
        self.game_mode = mode
        self.apply_player_names()
        self.start_selected_game_mode(mode)

    def show_mode_selection(self):
        if self.initialization_job is not None:
            try:
                self.root.after_cancel(self.initialization_job)
            except tk.TclError:
                pass
            self.initialization_job = None
        self.initializing = False
        self.initialize_button.config(state="normal")
        self.initialization_status_label.config(text="")
        self.new_game()
        self.landing_screen.grid_remove()
        self.mode_selection.grid()
        self.mode_selection.tkraise()
        self.select_mode_card(self.selected_mode)

    def apply_player_names(self):
        self.player_x_name = self.clean_player_name(
            self.player_x_entry.get(),
            "PLAYER X",
        )
        opponent_name = self.clean_player_name(
            self.player_o_entry.get(),
            "PLAYER O",
        )
        if self.game_mode == "pvc":
            self.computer_name = (
                "NEXUS CORE"
                if opponent_name == "PLAYER O"
                else opponent_name
            )
            self.player_o_name = self.computer_name
        else:
            self.player_o_name = opponent_name
            self.computer_name = "NEXUS CORE"

    def clean_player_name(self, name, fallback):
        cleaned = " ".join(name.strip().split())
        return (cleaned[:18] or fallback).upper()

    def get_player_name(self, player):
        if player == "X":
            return self.player_x_name
        if self.game_mode == "pvc":
            return self.computer_name
        return self.player_o_name

    def update_player_identity(self):
        if self.game_mode == "pvc":
            self.player_x_label.config(text=f"{self.player_x_name}  /  X")
            self.player_o_label.config(text=f"{self.computer_name}  /  O")
            self.mode_indicator_label.config(text="MODE: PLAYER VS COMPUTER")
        else:
            self.player_x_label.config(text=f"{self.player_x_name}  /  X")
            self.player_o_label.config(text=f"{self.player_o_name}  /  O")
            self.mode_indicator_label.config(text="MODE: PLAYER VS PLAYER")
        self.update_active_profile(self.current_players)

    def update_active_profile(self, player):
        inactive = self.PANEL_BORDER
        if player == "X":
            self.player_x_label.config(
                highlightbackground=self.CYAN,
                highlightcolor=self.CYAN,
                highlightthickness=2,
            )
            self.player_o_label.config(
                highlightbackground=inactive,
                highlightcolor=inactive,
                highlightthickness=1,
            )
        else:
            self.player_o_label.config(
                highlightbackground=self.VIOLET,
                highlightcolor=self.VIOLET,
                highlightthickness=2,
            )
            self.player_x_label.config(
                highlightbackground=inactive,
                highlightcolor=inactive,
                highlightthickness=1,
            )

    def add_hover_effect(self, button, normal_color, hover_color):
        button.bind(
            "<Enter>",
            lambda event: self.animate_button_color(button, hover_color),
        )
        button.bind(
            "<Leave>",
            lambda event: self.animate_button_color(button, normal_color),
        )

    def animate_button_color(self, button, target_color):
        pending_job = self.button_hover_jobs.pop(button, None)
        if pending_job is not None:
            try:
                self.root.after_cancel(pending_job)
            except tk.TclError:
                pass

        current_color = button.cget("bg")

        def update(step):
            progress = min(step + 1, 6) / 6
            button.config(bg=interpolate_color(current_color, target_color, progress))
            if progress < 1:
                job = self.root.after(20, lambda: update(step + 1))
                self.button_hover_jobs[button] = job
            else:
                self.button_hover_jobs.pop(button, None)

        update(0)

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        self.sound_button.config(
            text=f"SOUND: {'ON' if self.sound_enabled else 'OFF'}",
            fg=self.CYAN if self.sound_enabled else self.MUTED,
        )

    def play_tone(self, frequency):
        if not self.sound_enabled or not self.sound_available:
            return
        try:
            winsound.Beep(frequency, 70)
        except (RuntimeError, OSError):
            pass

    def create_match_panel(self):
        self.match_panel = tk.Frame(
            self.main_frame,
            bg=self.PANEL,
            highlightthickness=1,
            highlightbackground=self.CIRCUIT,
            highlightcolor=self.CIRCUIT,
            padx=18,
            pady=14,
        )
        self.match_panel.grid(in_=self.side_panel, row=1, column=0, sticky="ew")
        self.match_panel.grid_remove()

        self.match_title_label = tk.Label(
            self.match_panel,
            text="",
            font=("Segoe UI", 16, "bold"),
            bg=self.PANEL,
            fg=self.TEXT,
        )
        self.match_title_label.pack(pady=(0, 4))

        self.match_detail_label = tk.Label(
            self.match_panel,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=self.PANEL,
            fg=self.MUTED,
        )
        self.match_detail_label.pack(pady=(0, 4))

        self.match_identity_label = tk.Label(
            self.match_panel,
            text="",
            font=("Segoe UI", 10, "bold"),
            bg=self.PANEL,
            fg=self.TEXT,
        )
        self.match_identity_label.pack(pady=(0, 4))

        self.nexus_moment_label = tk.Label(
            self.match_panel,
            text="",
            font=("Segoe UI", 8, "bold"),
            bg=self.PANEL,
            fg=self.CYAN,
        )
        self.nexus_moment_label.pack(pady=(0, 10))

        match_actions = tk.Frame(self.match_panel, bg=self.PANEL)
        match_actions.pack(fill="x")
        for column in range(3):
            match_actions.grid_columnconfigure(column, weight=1)

        play_again = tk.Button(
            match_actions,
            text="PLAY AGAIN",
            font=("Segoe UI", 9, "bold"),
            bg=self.CYAN,
            fg=self.MIDNIGHT,
            activebackground="#67E8F9",
            activeforeground=self.MIDNIGHT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.request_new_round,
            padx=12,
            pady=10,
        )
        self.play_again_button = play_again
        play_again.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        self.rematch_button = tk.Button(
            match_actions,
            text="REMATCH",
            font=("Segoe UI", 9, "bold"),
            bg=self.VIOLET,
            fg=self.WHITE,
            activebackground="#C084FC",
            activeforeground=self.MIDNIGHT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.request_new_round,
            padx=12,
            pady=10,
        )
        self.rematch_button.grid(row=0, column=1, padx=4, sticky="ew")

        main_menu = tk.Button(
            match_actions,
            text="MAIN MENU",
            font=("Segoe UI", 9, "bold"),
            bg=self.PANEL_LIGHT,
            fg=self.TEXT,
            activebackground=self.PANEL_BORDER,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.request_main_menu,
            padx=12,
            pady=10,
        )
        main_menu.grid(row=0, column=2, padx=(4, 0), sticky="ew")

        view_statistics = tk.Button(
            self.match_panel,
            text="VIEW STATISTICS",
            font=("Segoe UI", 9, "bold"),
            bg=self.PANEL,
            fg=self.CYAN,
            activebackground=self.PANEL_LIGHT,
            activeforeground=self.WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.open_career_stats,
            padx=12,
            pady=9,
        )
        view_statistics.pack(fill="x", pady=(8, 0))
        self.add_hover_effect(play_again, self.CYAN, "#67E8F9")
        self.add_hover_effect(self.rematch_button, self.VIOLET, "#C084FC")
        self.add_hover_effect(main_menu, self.PANEL_LIGHT, self.PANEL_BORDER)
        self.add_hover_effect(view_statistics, self.PANEL, self.PANEL_LIGHT)

    def show_post_match(self, winner):
        self.actions_frame.grid_remove()
        self.match_panel.grid()
        self.post_match_visible = True
        self.match_announcement_state = True
        self.controls_locked = False
        if self.game_mode == "pvc":
            self.play_again_button.grid_remove()
            self.rematch_button.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        else:
            self.rematch_button.grid_remove()
            self.play_again_button.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        if winner:
            winner_name = self.get_player_name(winner)
            accent = self.CYAN if winner == "X" else self.VIOLET
            winning_combo = " / ".join(str(index + 1) for index in self.winning_cells)
            self.match_title_label.config(text="VICTORY", fg=accent)
            self.match_detail_label.config(
                text=f"{winner_name}  /  PLAYER {winner} WINS",
                fg=self.MUTED,
            )
            self.match_identity_label.config(
                text=f"WINNER: {winner_name}  /  SYMBOL: {winner}",
                fg=accent,
            )
            self.nexus_moment_label.config(
                text=(
                    f"NEXUS MOMENT  /  WINNING MOVE: TILE "
                    f"{self.last_move_index + 1}  /  COMBO: {winning_combo}"
                ),
                fg=accent,
            )
        else:
            self.match_title_label.config(
                text="STALEMATE",
                fg=self.CYAN,
            )
            self.match_detail_label.config(
                text="NO WINNER THIS ROUND",
                fg=self.MUTED,
            )
            self.match_identity_label.config(
                text="MATCH RESULT: DRAW",
                fg=self.VIOLET,
            )
            self.nexus_moment_label.config(
                text="NEXUS MOMENT  /  FINAL BOARD  /  NO WINNING LINE",
                fg=self.CYAN,
            )
        self.animate_post_match_title(0)

    def schedule_post_match(self, winner):
        if self.match_panel_job is not None:
            try:
                self.root.after_cancel(self.match_panel_job)
            except tk.TclError:
                pass
        self.match_panel_job = self.root.after(
            850,
            lambda: self.show_post_match(winner),
        )

    def animate_post_match_title(self, step):
        if not self.post_match_visible:
            return
        accent = self.CYAN if step % 2 == 0 else self.VIOLET
        self.match_title_label.config(fg=accent)
        if step < 5:
            self.root.after(110, lambda: self.animate_post_match_title(step + 1))

    def hide_post_match(self):
        self.match_panel.grid_remove()
        self.actions_frame.grid()
        self.post_match_visible = False
        self.match_announcement_state = False
        self.play_again_button.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        self.rematch_button.grid(row=0, column=1, padx=4, sticky="ew")

    def request_new_round(self):
        if self.controls_locked:
            return
        self.controls_locked = True
        self.root.after(80, self.new_game)

    def request_new_game(self):
        if self.controls_locked:
            return
        if self.game_over:
            self.request_new_round()
            return
        confirmed = messagebox.askyesno(
            "Abandon current match",
            "Start a new round and abandon the unfinished match?",
            parent=self.root,
        )
        if confirmed:
            self.request_new_round()

    def request_main_menu(self):
        if self.controls_locked:
            return
        if not self.game_over and not self.post_match_visible:
            confirmed = messagebox.askyesno(
                "Return to main menu",
                "Abandon the unfinished match and return to the mode-selection screen?",
                parent=self.root,
            )
            if not confirmed:
                return
        self.show_mode_selection()

    def player_move(self, index):
        if (
            self.game_over
            or self.ai_thinking
            or self.board[index] != ""
            or (self.game_mode == "pvc" and self.current_players == "O")
        ):
            return

        self.place_move(index, self.current_players)

    def place_move(self, index, player):
        self.board[index] = player
        self.last_move_index = index
        self.log_event(
            f"PLAYER_{player}_SELECTED_CELL",
            "PASS",
        )
        self.play_tone(620 if player == "X" else 480)
        self.animate_symbol(index, player)
        self.check_game_status()

    def schedule_ai_move(self):
        if (
            self.game_mode != "pvc"
            or self.game_over
            or self.current_players != "O"
            or self.ai_thinking
            or self.ai_job is not None
        ):
            return
        self.ai_thinking = True
        self.log_event("NEXUS_CORE_ANALYZING", "WARN")
        self.board_canvas.config(cursor="watch")
        self.status_label.config(text="NEXUS CORE IS THINKING...", fg=self.VIOLET)
        self.active_player_label.config(
            text=f"AI TURN: {self.get_player_name('O')}",
            fg=self.VIOLET,
        )
        status_job = self.root.after(280, self.show_ai_personality_message)
        self.ai_status_jobs.append(status_job)
        self.ai_job = self.root.after(650, self.make_ai_move)

    def show_ai_personality_message(self):
        if not self.ai_thinking or self.game_over:
            return
        self.status_label.config(
            text=choose_ai_status_message(),
            fg=self.VIOLET,
        )

    def make_ai_move(self):
        self.ai_job = None
        for job in self.ai_status_jobs:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
        self.ai_status_jobs.clear()
        self.ai_thinking = False
        self.board_canvas.config(cursor="hand2")
        if self.game_over or self.game_mode != "pvc" or self.current_players != "O":
            return
        index = choose_medium_move(self.board)
        if index is not None:
            self.place_move(index, "O")

    def switch_player(self):
        self.current_players = "O" if self.current_players == "X" else "X"

    def get_winning_cells(self):
        return get_winning_cells(self.board)

    def check_winner(self):
        return get_winner(self.board)

    def check_draw(self):
        return is_draw(self.board)

    def check_game_status(self):
        if self.game_over:
            return
        winner = self.check_winner()

        if winner:
            self.game_over = True
            self.winning_cells = self.get_winning_cells()
            self.winning_player = winner
            self.statistics.record_result(self.game_mode, winner)
            self.sync_current_scores()
            self.log_event("WIN_CONDITION_DETECTED", "PASS")
            accent = self.CYAN if winner == "X" else self.VIOLET
            winner_name = self.get_player_name(winner)
            self.status_label.config(text="VICTORY DETECTED", fg=accent)
            self.active_player_label.config(text=f"MATCH WON: {winner_name}", fg=accent)
            self.update_active_profile(winner)
            self.update_scoreboard()
            self.animate_winning_line(winner)
            self.schedule_post_match(winner)
            self.play_tone(880)
            self.log_event("MATCH_COMPLETED", "PASS")
            return

        if self.check_draw():
            self.game_over = True
            self.statistics.record_result(self.game_mode, None)
            self.sync_current_scores()
            self.log_event("MATCH_DRAWN", "WARN")
            self.status_label.config(text="MATCH DRAWN", fg=self.MUTED)
            self.active_player_label.config(text="MATCH RESULT: DRAW", fg=self.MUTED)
            self.update_scoreboard()
            self.animate_draw_experience()
            self.schedule_post_match(None)
            self.play_tone(420)
            self.log_event("MATCH_COMPLETED", "PASS")
            return

        self.switch_player()
        accent = self.CYAN if self.current_players == "X" else self.VIOLET
        active_name = self.get_player_name(self.current_players)
        self.status_label.config(
            text=f"PLAYER {self.current_players}'S TURN",
            fg=accent,
        )
        self.active_player_label.config(
            text=f"ACTIVE: {active_name}",
            fg=accent,
        )
        self.update_active_profile(self.current_players)
        self.schedule_ai_move()

    def update_scoreboard(self):
        if hasattr(self, "score_o_heading_label"):
            self.score_o_heading_label.config(
                text="CORE WINS" if self.game_mode == "pvc" else "O WINS"
            )
        self.score_x_label.config(text=str(self.scores["X"]))
        self.score_o_label.config(text=str(self.scores["O"]))
        self.score_draw_label.config(text=str(self.scores["Draw"]))
        self.score_total_label.config(text=str(self.scores["Total"]))
        mode_stats = self.statistics.get_mode(self.game_mode)
        if self.game_mode == "pvc":
            x_percentage = mode_stats["Human_win_percentage"]
            o_percentage = mode_stats["Core_win_percentage"]
            longest_x = mode_stats["longest_Human_streak"]
            longest_o = mode_stats["longest_Core_streak"]
            streak_player = mode_stats["current_streak"]["player"]
            streak_label = "HUMAN" if streak_player == "Human" else "CORE"
        else:
            x_percentage = mode_stats["X_win_percentage"]
            o_percentage = mode_stats["O_win_percentage"]
            longest_x = mode_stats["longest_X_streak"]
            longest_o = mode_stats["longest_O_streak"]
            streak_player = mode_stats["current_streak"]["player"]
            streak_label = streak_player or "NONE"
        draw_percentage = (
            round(mode_stats["Draw"] * 100 / mode_stats["Total"], 1)
            if mode_stats["Total"]
            else 0
        )
        current_streak = mode_stats["current_streak"]["count"]
        longest_streak = max(longest_x, longest_o)
        self.score_x_percentage_label.config(text=f"{x_percentage:.1f}%")
        self.score_o_percentage_label.config(text=f"{o_percentage:.1f}%")
        self.score_draw_percentage_label.config(text=f"{draw_percentage:.1f}%")
        self.score_mode_label.config(text="PVC" if self.game_mode == "pvc" else "PVP")
        self.score_streak_label.config(
            text=(
                f"CURRENT STREAK: {streak_label} × {current_streak}"
                if current_streak
                else "CURRENT STREAK: NONE"
            )
        )
        self.score_longest_label.config(
            text=f"LONGEST STREAK: {longest_streak}"
        )

    def new_game(self):
        self.controls_locked = False
        self.cancel_animations()
        if self.match_panel_job is not None:
            try:
                self.root.after_cancel(self.match_panel_job)
            except tk.TclError:
                pass
            self.match_panel_job = None
        if self.ai_job is not None:
            self.root.after_cancel(self.ai_job)
            self.ai_job = None
        for job in self.ai_status_jobs:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
        self.ai_status_jobs.clear()
        self.board = [""] * 9
        self.current_players = "X"
        self.game_over = False
        self.ai_thinking = False
        self.winning_cells = ()
        self.winning_player = None
        self.winning_line_items = []
        self.last_move_index = None
        self.match_started_at = time.monotonic()
        self.event_sequence = 0
        self.event_stream = []
        self.log_event("MATCH_INITIALIZED", "PASS")
        self.board_canvas.config(cursor="hand2")
        self.draw_quantum_board()
        self.hide_post_match()
        active_name = self.get_player_name("X")
        self.status_label.config(text="PLAYER X'S TURN", fg=self.CYAN)
        self.active_player_label.config(text=f"ACTIVE: {active_name}", fg=self.CYAN)
        self.update_active_profile("X")

    def reset_scores(self):
        confirmed = messagebox.askyesno(
            "Reset all scores",
            "Reset X wins, O wins, draws, and total matches?",
            parent=self.root,
        )
        if not confirmed:
            return
        self.statistics.reset()
        self.load_mode_scores()
        self.update_scoreboard()

    def open_career_stats(self):
        summary = self.statistics.career_summary()
        panel = tk.Toplevel(self.root)
        panel.title("NEXUS CAREER STATS")
        panel.geometry("760x520")
        panel.minsize(720, 480)
        panel.configure(bg=self.MIDNIGHT)
        panel.transient(self.root)

        tk.Label(
            panel,
            text="NEXUS CAREER",
            font=("Inter Display", 24, "normal"),
            bg=self.MIDNIGHT,
            fg=self.WHITE,
        ).pack(pady=(26, 4))
        tk.Label(
            panel,
            text="PERFORMANCE PROFILE",
            font=self.FONT_MONO,
            bg=self.MIDNIGHT,
            fg=self.CYAN,
        ).pack(pady=(0, 18))

        items = (
            ("TOTAL MATCHES", summary["total_matches"]),
            ("TOTAL VICTORIES", summary["total_victories"]),
            ("TOTAL DEFEATS", summary["total_defeats"]),
            ("DRAW PERCENTAGE", f"{summary['draw_percentage']:.1f}%"),
            ("WIN RATE", f"{summary['win_rate']:.1f}%"),
            ("MOST SUCCESSFUL", summary["most_successful"]),
            ("HUMAN VICTORIES", summary["human_wins"]),
            ("NEXUS CORE VICTORIES", summary["core_wins"]),
        )
        grid = tk.Frame(panel, bg=self.MIDNIGHT)
        grid.pack(fill="both", expand=True, padx=26)
        for column in range(2):
            grid.grid_columnconfigure(column, weight=1)
        for index, (label, value) in enumerate(items):
            row = tk.Frame(
                grid,
                bg=self.PANEL,
                highlightthickness=1,
                highlightbackground="#252525",
                highlightcolor="#252525",
                padx=12,
                pady=10,
            )
            row.grid(
                row=index // 2,
                column=index % 2,
                padx=6,
                pady=6,
                sticky="nsew",
            )
            tk.Label(
                row,
                text=label,
                font=self.FONT_MONO,
                bg=self.PANEL,
                fg=self.MUTED,
                anchor="w",
            ).pack(fill="x")
            tk.Label(
                row,
                text=str(value),
                font=("Geist Mono", 22, "normal"),
                bg=self.PANEL,
                fg=self.CYAN,
                anchor="e",
            ).pack(fill="x", pady=(8, 0))

        close = tk.Button(
            panel,
            text="CLOSE",
            font=self.FONT_MONO,
            bg=self.WHITE,
            fg="#121212",
            activebackground="#E5E5E5",
            activeforeground="#121212",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=panel.destroy,
            padx=18,
            pady=9,
        )
        close.pack(pady=(16, 20), fill="x", padx=26)


def main():
    root = tk.Tk()
    TicTacTo(root)
    root.mainloop()


if __name__ == "__main__":
    main()

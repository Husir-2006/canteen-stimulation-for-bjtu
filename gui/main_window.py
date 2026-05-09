from __future__ import annotations

import ctypes
import os
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

# Allow running this file directly or via main.py from the project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: F401 — side-effect: registers TkAgg
from matplotlib.figure import Figure

from analysis_module import AnalysisModule
from config_module import load_config
from simulation_engine import SimulationEngine

from ._animation_mixin import AnimationMixin
from ._config_mixin import ConfigMixin
from ._result_mixin import ResultMixin
from ._sim_mixin import SimMixin
from .widgets import ScrollableFrame, SegmentedControl

matplotlib.use("TkAgg")
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False


class MainWindow(AnimationMixin, ResultMixin, SimMixin, ConfigMixin, tk.Tk):
    """
    Main application window.

    Functionality is split across four mixin classes:
      ConfigMixin    — parameter form, building/canteen tables, config I/O
      SimMixin       — simulation lifecycle, progress updates, pause/resume/stop
      ResultMixin    — result page rendering, charts, export
      AnimationMixin — progress bar, status dot, header bubbles, fade-in
    """

    def __init__(self):
        super().__init__()

        # ── Colour palette ─ Neumorphism (soft 3D) + Flat (vivid solids) ─────
        self.colors = {
            "bg": "#E8ECF1",           # warm cool-grey, neumorphism page
            "surface": "#FFFFFF",      # card face
            "surface_soft": "#F2F5F9", # secondary surface
            "surface_alt": "#FAFBFC",  # subtle inset
            "text": "#1F2937",         # slate
            "muted": "#6B7280",        # muted slate
            "border": "#D1D8E0",       # very soft border
            "border_soft": "#E5E9EE",  # almost-invisible
            "accent": "#3B82F6",       # flat vivid blue
            "accent_soft": "#DBEAFE",  # accent tint
            "accent_alt": "#10B981",   # flat green
            "warning": "#F59E0B",      # flat amber
            "danger": "#EF4444",       # flat red
            "shadow": "#C7CDD6",       # neumorphism dark shadow
            "shadow_soft": "#DCE0E7",  # neumorphism light shadow
            "highlight": "#FFFFFF",    # neumorphism highlight (top-left)
        }

        self.title("食堂就餐仿真优化中心")
        self.geometry("1480x920")
        self.minsize(1260, 820)
        self.configure(bg=self.colors["bg"])
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(60, self._apply_window_chrome)

        self._setup_fonts()
        self._setup_styles()

        # ── Services ──────────────────────────────────────────────────────────
        self.config_data = load_config()
        self.engine = SimulationEngine()
        self.analyzer = AnalysisModule()

        # ── Simulation state ──────────────────────────────────────────────────
        self.simulation_df: pd.DataFrame | None = None
        self.canteen_records: dict[str, pd.DataFrame] = {}
        self.analysis_result: dict | None = None
        self.simulation_meta: dict = {}
        self.is_simulating = False
        self.sim_thread: threading.Thread | None = None
        self.pause_event = threading.Event()
        self.stop_event = threading.Event()

        # ── Animation state ───────────────────────────────────────────────────
        self._progress_target = 0.0
        self._progress_animating = False
        self._pulse_tick = 0
        self._hero_tick = 0
        self._latest_logged_minute = -1
        self._chart_figures: list[Figure] = []
        self._chart_canvases: list[FigureCanvasTkAgg] = []

        # ── Config form metadata ──────────────────────────────────────────────
        self.field_specs = [
            ("单窗口服务时长 (分钟/人)", "service_time", float),
            ("仿真时长 (分钟)", "sim_duration_minutes", int),
            ("下课前散客率 (人/分钟/食堂)", "background_rate_lunch_per_canteen", float),
            ("下课后散客率 (人/分钟/食堂)", "background_rate_after_per_canteen", float),
            ("下课前散客集中时长 (分钟)", "pre_peak_minutes", int),
            ("下课脉冲扩散 (分钟)", "pulse_spread_minutes", int),
            ("下课学生去食堂比例", "to_canteen_ratio", float),
            ("动画节奏 (秒)", "tick_sleep", float),
        ]
        self.preset_configs = {
            "默认（午餐高峰）": {
                "service_time": 0.5, "sim_duration_minutes": 150,
                "background_rate_lunch_per_canteen": 30.0,
                "background_rate_after_per_canteen": 12.0,
                "pre_peak_minutes": 60, "pulse_spread_minutes": 13,
                "to_canteen_ratio": 0.9, "tick_sleep": 0.02,
            },
            "拥堵压力": {
                "service_time": 0.6, "sim_duration_minutes": 150,
                "background_rate_lunch_per_canteen": 45.0,
                "background_rate_after_per_canteen": 18.0,
                "pre_peak_minutes": 60, "pulse_spread_minutes": 8,
                "to_canteen_ratio": 0.95, "tick_sleep": 0.02,
            },
            "快速演示": {
                "service_time": 0.5, "sim_duration_minutes": 90,
                "background_rate_lunch_per_canteen": 25.0,
                "background_rate_after_per_canteen": 10.0,
                "pre_peak_minutes": 45, "pulse_spread_minutes": 10,
                "to_canteen_ratio": 0.9, "tick_sleep": 0.012,
            },
        }
        self.entries: dict[str, ttk.Entry] = {}

        # ── StringVars ────────────────────────────────────────────────────────
        self.header_caption_var = tk.StringVar()
        self.config_overview_var = tk.StringVar()
        self.result_headline_var = tk.StringVar(value="结果将在仿真完成后自动生成")
        self.result_subheadline_var = tk.StringVar(value="当前结果页已支持完整滚动浏览和右侧滚动条。")
        self.status_var = tk.StringVar(value="等待开始")
        self.phase_var = tk.StringVar(value="请先保存配置，然后启动仿真。")
        self.progress_text_var = tk.StringVar(value="0%")
        self.live_vars = {
            "minute": tk.StringVar(value="0 / 0"),
            "queue": tk.StringVar(value="0"),
            "wait": tk.StringVar(value="0.00 分钟"),
            "served": tk.StringVar(value="0"),
            "util": tk.StringVar(value="0%"),
            "busiest": tk.StringVar(value="-"),
        }

        # ── Build UI ──────────────────────────────────────────────────────────
        self._build_shell()
        self._fill_entries_from_config()
        self._populate_config_tables()
        self.refresh_config_overview()
        self._render_result_placeholder()
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")

        self.after(80, self._fade_in_window)
        self.after(90, self._animate_header_bubbles)
        self.after(120, self._animate_status_dot)

    # ── Font setup ────────────────────────────────────────────────────────────

    def _setup_fonts(self):
        families = set(tkfont.families())

        def choose(options, size, weight="normal"):
            for opt in options:
                if opt in families:
                    return (opt, size, weight)
            return ("Segoe UI", size, weight)

        self.font_title   = choose(["SF Pro Display", "Segoe UI Semibold", "Microsoft YaHei UI"], 26, "bold")
        self.font_section = choose(["SF Pro Display", "Segoe UI Semibold", "Microsoft YaHei UI"], 14, "bold")
        self.font_body    = choose(["SF Pro Text", "Segoe UI", "Microsoft YaHei UI"], 11)
        self.font_small   = choose(["SF Pro Text", "Segoe UI", "Microsoft YaHei UI"], 10)
        self.font_metric  = choose(["SF Pro Display", "Segoe UI Semibold", "Microsoft YaHei UI"], 20, "bold")
        self.font_stat    = choose(["SF Pro Display", "Segoe UI Semibold", "Microsoft YaHei UI"], 16, "bold")

    # ── ttk style setup ───────────────────────────────────────────────────────

    def _setup_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        # Flat vivid accent button
        s.configure("Accent.TButton", background=self.colors["accent"], foreground="#FFFFFF",
                    borderwidth=0, padding=(22, 11), font=self.font_body)
        s.map("Accent.TButton",
              background=[("active", "#2563EB"), ("pressed", "#1D4ED8"), ("disabled", "#A6BFE8")],
              foreground=[("disabled", "#F2F5F9")])
        # Neumorphism soft button: blends with bg, slight inset on press
        s.configure("Soft.TButton", background=self.colors["surface_soft"],
                    foreground=self.colors["text"], borderwidth=0, padding=(20, 11), font=self.font_body)
        s.map("Soft.TButton",
              background=[("active", "#E5E9EE"), ("pressed", "#D8DCE3"), ("disabled", "#F2F5F9")],
              foreground=[("disabled", "#A0A6B0")])
        s.configure("Danger.TButton", background=self.colors["danger"], foreground="#FFFFFF",
                    borderwidth=0, padding=(20, 11), font=self.font_body)
        s.map("Danger.TButton",
              background=[("active", "#DC2626"), ("pressed", "#B91C1C"), ("disabled", "#F5A5A0")])
        s.configure("Thin.Horizontal.TProgressbar",
                    troughcolor=self.colors["surface_soft"], bordercolor=self.colors["surface_soft"],
                    background=self.colors["accent"],
                    lightcolor=self.colors["accent"], darkcolor=self.colors["accent"])
        s.configure("Vertical.TScrollbar",
                    background=self.colors["surface_soft"], troughcolor=self.colors["bg"],
                    bordercolor=self.colors["bg"], arrowcolor=self.colors["muted"], relief="flat")
        s.configure("Treeview", rowheight=36, font=self.font_body,
                    background=self.colors["surface"], foreground=self.colors["text"],
                    fieldbackground=self.colors["surface"], borderwidth=0)
        s.configure("Treeview.Heading",
                    font=(self.font_body[0], self.font_body[1], "bold"),
                    background=self.colors["surface_soft"], foreground=self.colors["muted"],
                    relief="flat", padding=(10, 10))
        s.map("Treeview",
              background=[("selected", self.colors["accent_soft"])],
              foreground=[("selected", self.colors["text"])])

    # ── Shell / layout ────────────────────────────────────────────────────────

    def _build_shell(self):
        shell = tk.Frame(self, bg=self.colors["bg"])
        shell.pack(fill="both", expand=True, padx=24, pady=20)

        self._build_header(shell)

        tab_bar = tk.Frame(shell, bg=self.colors["bg"])
        tab_bar.pack(fill="x", pady=(18, 10))
        self._seg_ctrl = SegmentedControl(
            tab_bar, ["参数配置", "仿真运行", "结果分析"],
            self._on_tab_select,
            bg=self.colors["bg"], text_color=self.colors["text"],
            muted_color=self.colors["muted"], font=self.font_body,
        )
        self._seg_ctrl.pack(fill="x")

        page_container = tk.Frame(shell, bg=self.colors["bg"])
        page_container.pack(fill="both", expand=True)
        page_container.grid_rowconfigure(0, weight=1)
        page_container.grid_columnconfigure(0, weight=1)

        self.config_page = tk.Frame(page_container, bg=self.colors["bg"])
        self.sim_page    = tk.Frame(page_container, bg=self.colors["bg"])
        self.result_page = tk.Frame(page_container, bg=self.colors["bg"])
        self._pages = [self.config_page, self.sim_page, self.result_page]
        for page in self._pages:
            page.grid(row=0, column=0, sticky="nsew")

        self._build_config_page()
        self._build_sim_page()
        self._build_result_page()
        self._on_tab_select(0)

    def _build_header(self, parent):
        wrapper = tk.Frame(parent, bg=self.colors["bg"])
        wrapper.pack(fill="x")
        shadow_br = tk.Frame(wrapper, bg=self.colors["shadow"])
        shadow_br.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
        highlight_tl = tk.Frame(shadow_br, bg=self.colors["surface_soft"])
        highlight_tl.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))
        card = tk.Frame(highlight_tl, bg=self.colors["surface"])
        card.pack(fill="both", expand=True, padx=(1, 0), pady=(1, 0))

        inner = tk.Frame(card, bg=self.colors["surface"])
        inner.pack(fill="both", expand=True, padx=32, pady=26)

        left = tk.Frame(inner, bg=self.colors["surface"])
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="食堂就餐仿真优化中心",
                 bg=self.colors["surface"], fg=self.colors["text"],
                 font=self.font_title, anchor="w").pack(anchor="w")
        tk.Label(left, text="M/M/c 排队模型  ·  实时仿真  ·  智能分析",
                 bg=self.colors["surface"], fg=self.colors["muted"],
                 font=self.font_body, pady=8, anchor="w").pack(anchor="w")
        tk.Label(left, textvariable=self.header_caption_var,
                 bg=self.colors["surface"], fg=self.colors["muted"],
                 font=self.font_small, anchor="w").pack(anchor="w")

        self.hero_canvas = tk.Canvas(inner, width=240, height=110,
                                     bg=self.colors["surface"], highlightthickness=0, bd=0)
        self.hero_canvas.pack(side="right", padx=(24, 0))
        self.hero_canvas.create_oval(10, 15, 90, 95, fill="#DBEAFE", outline="")
        self.hero_canvas.create_oval(70, 5, 170, 105, fill="#E5F4FF", outline="")
        self.hero_canvas.create_oval(148, 22, 228, 102, fill="#DCFCE7", outline="")
        self.hero_canvas.create_text(119, 30, text="Queue Flow", fill=self.colors["accent"], font=self.font_small)
        self.hero_canvas.create_text(119, 56, text="Smooth Metrics", fill=self.colors["text"], font=self.font_section)
        self.hero_canvas.create_text(119, 82, text="Scroll All Results", fill=self.colors["muted"], font=self.font_small)
        self._hero_items = [
            {"id": 1, "base": (50, 55),  "radius": 40, "phase": 0.2, "amp_x": 6, "amp_y": 4},
            {"id": 2, "base": (120, 55), "radius": 50, "phase": 1.1, "amp_x": 9, "amp_y": 5},
            {"id": 3, "base": (188, 62), "radius": 40, "phase": 2.4, "amp_x": 5, "amp_y": 4},
        ]

    def _make_card(self, parent, title: str, subtitle: str | None = None):
        """Neumorphism card: soft drop shadow on bottom-right, faint highlight on top-left."""
        wrapper = tk.Frame(parent, bg=self.colors["bg"])

        # Bottom-right drop shadow (the "pressed-out" depth)
        shadow_br = tk.Frame(wrapper, bg=self.colors["shadow"])
        shadow_br.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))

        # Top-left highlight wrap (subtle lift against bg)
        highlight_tl = tk.Frame(shadow_br, bg=self.colors["surface_soft"])
        highlight_tl.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))

        # The actual card surface
        card = tk.Frame(highlight_tl, bg=self.colors["surface"])
        card.pack(fill="both", expand=True, padx=(1, 0), pady=(1, 0))

        inner = tk.Frame(card, bg=self.colors["surface"])
        inner.pack(fill="both", expand=True, padx=26, pady=22)
        tk.Label(inner, text=title, bg=self.colors["surface"], fg=self.colors["text"],
                 font=self.font_section).pack(anchor="w")
        if subtitle:
            tk.Label(inner, text=subtitle, bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_small, justify="left", anchor="w",
                     wraplength=900).pack(anchor="w", pady=(4, 0))
        tk.Frame(inner, bg=self.colors["border_soft"], height=1).pack(fill="x", pady=(14, 0))
        body = tk.Frame(inner, bg=self.colors["surface"])
        body.pack(fill="both", expand=True, pady=(14, 0))
        return wrapper, body

    def _make_scrollable(self, parent) -> ScrollableFrame:
        frame = ScrollableFrame(parent, self.colors["bg"])
        frame.pack(fill="both", expand=True)
        return frame

    # ── Tab navigation ────────────────────────────────────────────────────────

    def _on_tab_select(self, index: int):
        self._pages[index].tkraise()

    def _select_tab(self, page: tk.Frame):
        self._seg_ctrl.select(self._pages.index(page), trigger=False)
        page.tkraise()

    # ── Window chrome ─────────────────────────────────────────────────────────

    def _apply_window_chrome(self):
        try:
            self.update_idletasks()
            hwnd = int(self.wm_frame(), 16)
            pref = ctypes.c_int(2)  # DWMWCP_ROUND
            ctypes.windll.dwmapi.DwmSetWindowAttribute(  # type: ignore[attr-defined]
                hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref)
            )
        except Exception:
            pass  # Non-critical: rounded corners are cosmetic only

    def on_close(self):
        if self.is_simulating:
            if not messagebox.askyesno("确认退出", "仿真仍在运行中，确定要退出吗？"):
                return
            self.stop_event.set()
        self.destroy()

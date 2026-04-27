from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class ScrollableFrame(tk.Frame):
    def __init__(self, parent, bg_color: str, scrollbar_style: str = "Vertical.TScrollbar"):
        super().__init__(parent, bg=bg_color)
        self._bg_color = bg_color
        self.canvas = tk.Canvas(self, bg=bg_color, highlightthickness=0, bd=0, relief="flat")
        self.scrollbar = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview, style=scrollbar_style
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.inner = tk.Frame(self.canvas, bg=bg_color)
        self._window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_frame_configure(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfigure(self._window_id, width=event.width)

    def _bind_mousewheel(self, _event=None):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event=None):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def scroll_to_top(self):
        self.canvas.yview_moveto(0.0)


class SegmentedControl(tk.Canvas):
    """Apple-style pill segmented control replacing ttk.Notebook tabs."""

    _SEG_BG = "#E8E8ED"
    _SEL_BG = "#FFFFFF"
    _SEL_BORDER = "#C8C8CC"

    def __init__(self, parent, labels: list[str], on_select,
                 bg: str, text_color: str, muted_color: str, font, **kwargs):
        super().__init__(parent, bg=bg, highlightthickness=0, bd=0, height=44, **kwargs)
        self._labels = labels
        self._on_select = on_select
        self._selected = 0
        self._text_color = text_color
        self._muted_color = muted_color
        self._font = font
        self.bind("<Configure>", lambda _: self._draw())
        self.bind("<Button-1>", self._on_click)
        self.after_idle(self._draw)

    def select(self, index: int, trigger: bool = True):
        self._selected = index
        self._draw()
        if trigger:
            self._on_select(index)

    def _pill(self, x0: float, y0: float, x1: float, y1: float, r: float, **kw):
        pts = [
            x0 + r, y0,     x1 - r, y0,
            x1,     y0,     x1,     y0 + r,
            x1,     y1 - r, x1,     y1,
            x1 - r, y1,     x0 + r, y1,
            x0,     y1,     x0,     y1 - r,
            x0,     y0 + r, x0,     y0,
        ]
        return self.create_polygon(pts, smooth=True, **kw)

    def _draw(self):
        self.delete("all")
        W, H = self.winfo_width(), self.winfo_height()
        if W < 10:
            return
        n = len(self._labels)
        pad, r_outer, r_inner = 4, 12, 9
        seg_w = (W - pad * 2) / n
        self._pill(pad, pad, W - pad, H - pad, r_outer, fill=self._SEG_BG, outline="")
        for i, label in enumerate(self._labels):
            x0 = pad + i * seg_w + 3
            x1 = pad + (i + 1) * seg_w - 3
            cx, cy = (x0 + x1) / 2, H / 2
            if i == self._selected:
                self._pill(x0, pad + 3, x1, H - pad - 3, r_inner,
                           fill=self._SEL_BG, outline=self._SEL_BORDER)
                self.create_text(cx, cy, text=label, fill=self._text_color,
                                 font=(self._font[0], self._font[1], "bold"))
            else:
                self.create_text(cx, cy, text=label, fill=self._muted_color, font=self._font)

    def _on_click(self, event):
        W = self.winfo_width()
        n = len(self._labels)
        seg_w = (W - 8) / n
        i = min(n - 1, max(0, int((event.x - 4) / seg_w)))
        if i != self._selected:
            self.select(i)

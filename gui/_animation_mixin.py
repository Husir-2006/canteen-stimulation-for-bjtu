from __future__ import annotations

import math
import tkinter as tk


class AnimationMixin:
    """Progress bar, status dot, header bubble, and window fade-in animations."""

    def _set_progress_target(self, value: float):
        self._progress_target = max(0.0, min(100.0, float(value)))
        if not self._progress_animating:
            self._progress_animating = True
            self.after(20, self._animate_progress)

    def _animate_progress(self):
        current = float(self.progress["value"])
        delta = self._progress_target - current
        if abs(delta) < 0.35:
            self.progress["value"] = self._progress_target
            self.progress_text_var.set(f"{int(round(self._progress_target))}%")
            self._progress_animating = False
            return
        self.progress["value"] = current + delta * 0.22
        self.progress_text_var.set(f"{int(round(float(self.progress['value'])))}%")
        self.after(18, self._animate_progress)

    def _animate_status_dot(self):
        self._pulse_tick += 1
        if self.is_simulating and not self.pause_event.is_set():
            scale = 1.5 + math.sin(self._pulse_tick / 4.0) * 0.8
            color = self._mix_color(
                self.colors["accent"], "#D8ECFF",
                (math.sin(self._pulse_tick / 5.0) + 1.0) / 2.0,
            )
            self.status_canvas.coords(self.status_dot, 8 - scale, 8 - scale, 22 + scale, 22 + scale)
        elif self.is_simulating and self.pause_event.is_set():
            color = self.colors["warning"]
            self.status_canvas.coords(self.status_dot, 8, 8, 22, 22)
        elif self.simulation_df is not None and not self.is_simulating:
            color = self.colors["accent_alt"]
            self.status_canvas.coords(self.status_dot, 8, 8, 22, 22)
        else:
            color = "#A3AEBF"
            self.status_canvas.coords(self.status_dot, 8, 8, 22, 22)
        self.status_canvas.itemconfigure(self.status_dot, fill=color)
        self.after(80, self._animate_status_dot)

    def _animate_header_bubbles(self):
        self._hero_tick += 1
        for item in self._hero_items:
            cx = item["base"][0] + math.sin(self._hero_tick / 18.0 + item["phase"]) * item["amp_x"]
            cy = item["base"][1] + math.cos(self._hero_tick / 22.0 + item["phase"]) * item["amp_y"]
            r = item["radius"]
            self.hero_canvas.coords(item["id"], cx - r, cy - r, cx + r, cy + r)
        self.after(90, self._animate_header_bubbles)

    def _fade_in_window(self):
        try:
            self.attributes("-alpha", 0.92)
            self._fade_value = 0.92
            self.after(20, self._step_fade_in)
        except tk.TclError:
            return

    def _step_fade_in(self):
        self._fade_value += 0.02
        if self._fade_value >= 1.0:
            self.attributes("-alpha", 1.0)
            return
        self.attributes("-alpha", self._fade_value)
        self.after(24, self._step_fade_in)

    @staticmethod
    def _mix_color(color_a: str, color_b: str, ratio: float) -> str:
        ratio = min(1.0, max(0.0, ratio))

        def to_rgb(v: str):
            v = v.lstrip("#")
            return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))

        rgb_a, rgb_b = to_rgb(color_a), to_rgb(color_b)
        mixed = tuple(round(rgb_a[i] + (rgb_b[i] - rgb_a[i]) * ratio) for i in range(3))
        return f"#{mixed[0]:02X}{mixed[1]:02X}{mixed[2]:02X}"

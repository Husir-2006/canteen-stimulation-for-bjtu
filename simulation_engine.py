from __future__ import annotations

import random
import time
from collections import deque
from typing import Callable

import numpy as np
import pandas as pd


ProgressCallback = Callable[[dict], None]

# Rolling window size (minutes) for recent waiting time calculation
_ROLLING_WINDOW = 60


class SimulationEngine:
    def simulate(
        self,
        config: dict,
        sim_duration_minutes: int | None = None,
        progress_callback: ProgressCallback | None = None,
        pause_event=None,
        stop_event=None,
    ):
        duration = int(sim_duration_minutes or config.get("sim_duration_minutes", 90))
        arrival_rate = max(0.1, float(config.get("arrival_rate", 20.0)))
        service_time = max(0.1, float(config.get("service_time", 0.55)))
        peak_multiplier = max(1.0, float(config.get("peak_multiplier", 1.35)))
        burst_ratio = min(1.0, max(0.05, float(config.get("burst_ratio", 0.35))))
        tick_sleep = min(0.2, max(0.0, float(config.get("tick_sleep", 0.025))))

        teaching_buildings = list(config.get("teaching_buildings", []))
        canteens = list(config.get("canteens", []))
        if not canteens:
            raise ValueError("至少需要配置 1 个食堂")

        queues = [deque() for _ in canteens]
        windows_busy_until = [[0] * max(1, int(c.get("windows", 1))) for c in canteens]
        canteen_names = [str(c.get("name", f"食堂{i + 1}")) for i, c in enumerate(canteens)]
        canteen_records = {name: [] for name in canteen_names}
        canteen_totals = {name: {"arrivals": 0, "served": 0} for name in canteen_names}

        data = []
        total_arrivals = 0
        total_served = 0
        waiting_times: list[float] = []
        rolling_waits: deque[float] = deque(maxlen=_ROLLING_WINDOW)
        service_rate = 1.0 / service_time

        peak_start = max(0, duration // 4)
        peak_end = min(duration - 1, peak_start + max(10, duration // 3))

        for minute in range(duration):
            if self._should_stop(pause_event, stop_event):
                break

            minute_arrivals = self._generate_arrivals(
                minute=minute,
                duration=duration,
                arrival_rate=arrival_rate,
                peak_start=peak_start,
                peak_end=peak_end,
                peak_multiplier=peak_multiplier,
            )
            total_arrivals += minute_arrivals
            self._distribute_arrivals(queues, canteens, minute, minute_arrivals, canteen_totals)

            burst_students = 0
            for building in teaching_buildings:
                if minute in building.get("end_times", []):
                    burst = int(max(0, building.get("students", 0)) * burst_ratio)
                    burst_students += burst
                    total_arrivals += burst
                    self._distribute_arrivals(queues, canteens, minute, burst, canteen_totals)

            queue_lengths, utilizations, seat_saturations, current_busiest, new_served = (
                self._process_canteens(
                    minute, canteens, canteen_names, queues, windows_busy_until,
                    waiting_times, rolling_waits, canteen_records, canteen_totals, service_rate,
                )
            )
            total_served += new_served

            avg_wait = round(sum(waiting_times) / len(waiting_times), 2) if waiting_times else 0.0
            recent_wait = round(sum(rolling_waits) / len(rolling_waits), 2) if rolling_waits else 0.0
            avg_util = round(sum(utilizations) / len(utilizations), 1) if utilizations else 0.0
            avg_seat = round(sum(seat_saturations) / len(seat_saturations), 1) if seat_saturations else 0.0
            global_queue = sum(queue_lengths)

            data.append({
                "time": minute,
                "minute_arrivals": minute_arrivals,
                "burst_arrivals": burst_students,
                "queue_length": global_queue,
                "avg_waiting_time": avg_wait,
                "recent_waiting_time": recent_wait,
                "window_utilization": avg_util,
                "seat_saturation": avg_seat,
                "total_students_served": total_served,
                "total_students_arrived": total_arrivals,
                "busiest_canteen": current_busiest[0],
            })

            if progress_callback is not None:
                progress_callback({
                    "minute": minute,
                    "duration": duration,
                    "progress": ((minute + 1) / duration) * 100,
                    "queue_length": global_queue,
                    "avg_waiting_time": avg_wait,
                    "recent_waiting_time": recent_wait,
                    "window_utilization": avg_util,
                    "total_students_served": total_served,
                    "total_students_arrived": total_arrivals,
                    "busiest_canteen": current_busiest[0],
                })

            if tick_sleep:
                time.sleep(tick_sleep)

        result_df = pd.DataFrame(data)
        canteen_frames = {name: pd.DataFrame(records) for name, records in canteen_records.items()}
        meta = {
            "completed_minutes": int(len(result_df)),
            "requested_minutes": int(duration),
            "stopped_early": len(result_df) < duration,
            "total_arrivals": int(total_arrivals),
            "total_served": int(total_served),
            "peak_window": [int(peak_start), int(peak_end)],
        }
        return result_df, canteen_frames, meta

    @staticmethod
    def _should_stop(pause_event, stop_event) -> bool:
        """Block while paused; return True if simulation should stop."""
        if stop_event is not None and stop_event.is_set():
            return True
        while pause_event is not None and pause_event.is_set():
            if stop_event is not None and stop_event.is_set():
                return True
            time.sleep(0.05)
        return stop_event is not None and stop_event.is_set()

    @staticmethod
    def _process_canteens(
        minute: int,
        canteens: list,
        canteen_names: list[str],
        queues: list[deque],
        windows_busy_until: list[list[int]],
        waiting_times: list[float],
        rolling_waits: deque,
        canteen_records: dict,
        canteen_totals: dict,
        service_rate: float,
    ) -> tuple[list, list, list, tuple, int]:
        """Process all canteens for one minute tick. Returns metric lists and served count delta."""
        queue_lengths = []
        utilizations = []
        seat_saturations = []
        current_busiest = ("", 0)
        served_delta = 0

        for index, canteen in enumerate(canteens):
            name = canteen_names[index]
            queue = queues[index]
            num_windows = max(1, int(canteen.get("windows", 1)))
            seats = max(1, int(canteen.get("seats", 1)))
            served_this_minute = 0

            for window_index in range(num_windows):
                if windows_busy_until[index][window_index] <= minute and queue:
                    arrival_minute = queue.popleft()
                    wait_time = minute - arrival_minute
                    waiting_times.append(wait_time)
                    rolling_waits.append(wait_time)
                    service_duration = max(1, round(random.expovariate(service_rate)))
                    windows_busy_until[index][window_index] = minute + service_duration
                    served_this_minute += 1
                    served_delta += 1
                    canteen_totals[name]["served"] += 1

            busy_windows = sum(1 for t in windows_busy_until[index] if t > minute)
            current_queue = len(queue)
            utilization = round((busy_windows / num_windows) * 100, 1)
            seat_saturation = round(min(100.0, (current_queue / seats) * 100), 1)

            queue_lengths.append(current_queue)
            utilizations.append(utilization)
            seat_saturations.append(seat_saturation)

            if current_queue > current_busiest[1]:
                current_busiest = (name, current_queue)

            recent_wait = (
                round(sum(rolling_waits) / len(rolling_waits), 2) if rolling_waits else 0.0
            )
            canteen_records[name].append({
                "time": minute,
                "queue_length": current_queue,
                "served_this_minute": served_this_minute,
                "served_total": canteen_totals[name]["served"],
                "arrivals_total": canteen_totals[name]["arrivals"],
                "window_utilization": utilization,
                "seat_saturation": seat_saturation,
                "recent_waiting_time": recent_wait,
            })

        return queue_lengths, utilizations, seat_saturations, current_busiest, served_delta

    @staticmethod
    def _generate_arrivals(
        minute: int,
        duration: int,
        arrival_rate: float,
        peak_start: int,
        peak_end: int,
        peak_multiplier: float,
    ) -> int:
        smooth_wave = 1.0 + 0.18 * np.sin((minute / max(duration, 1)) * np.pi * 2.0)
        rate = arrival_rate * smooth_wave
        if peak_start <= minute <= peak_end:
            rate *= peak_multiplier
        return int(np.random.poisson(max(rate, 0.1)))

    @staticmethod
    def _distribute_arrivals(queues, canteens, minute: int, count: int, canteen_totals: dict):
        if count <= 0:
            return

        weights = []
        for index, canteen in enumerate(canteens):
            queue_penalty = max(1, len(queues[index]))
            attractiveness = max(1, int(canteen.get("seats", 1))) * 0.002
            throughput = max(1, int(canteen.get("windows", 1))) * 1.4
            weights.append((attractiveness + throughput) / queue_penalty)

        chosen_indexes = random.choices(range(len(canteens)), weights=weights, k=count)
        for index in chosen_indexes:
            queues[index].append(minute)
            name = str(canteens[index].get("name", f"食堂{index + 1}"))
            canteen_totals[name]["arrivals"] += 1

from __future__ import annotations

import random
import time
from collections import defaultdict, deque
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
        duration = int(sim_duration_minutes or config.get("sim_duration_minutes", 150))
        service_time = max(0.05, float(config.get("service_time", 0.5)))
        bg_lunch_pc = max(0.0, float(config.get("background_rate_lunch_per_canteen", 30.0)))
        bg_after_pc = max(0.0, float(config.get("background_rate_after_per_canteen", 12.0)))
        pre_peak_minutes = max(1, int(config.get("pre_peak_minutes", 60)))
        pulse_spread = max(1, int(config.get("pulse_spread_minutes", 13)))
        to_canteen_ratio = min(1.0, max(0.0, float(config.get("to_canteen_ratio", 0.9))))
        tick_sleep = min(0.2, max(0.0, float(config.get("tick_sleep", 0.02))))

        teaching_buildings = list(config.get("teaching_buildings", []))
        canteens = list(config.get("canteens", []))
        if not canteens:
            raise ValueError("至少需要配置 1 个食堂")
        n_canteens = len(canteens)

        queues = [deque() for _ in canteens]
        windows_busy_until = [
            [0.0] * max(1, int(c.get("windows", 1))) for c in canteens
        ]
        canteen_names = [
            str(c.get("name", f"食堂{i + 1}")) for i, c in enumerate(canteens)
        ]
        canteen_records = {name: [] for name in canteen_names}
        canteen_totals = {name: {"arrivals": 0, "served": 0} for name in canteen_names}

        # Pre-compute end-of-class pulses: each building's students spread evenly
        # across pulse_spread minutes starting from each end_time.
        pulse_rate_per_minute: dict[int, float] = defaultdict(float)
        all_end_times: list[int] = []
        for building in teaching_buildings:
            students_to_canteen = (
                float(max(0, int(building.get("students", 0)))) * to_canteen_ratio
            )
            for raw_end in building.get("end_times", []):
                try:
                    end_time = int(raw_end)
                except (TypeError, ValueError):
                    continue
                all_end_times.append(end_time)
                per_min = students_to_canteen / pulse_spread
                for offset in range(pulse_spread):
                    pulse_rate_per_minute[end_time + offset] += per_min

        first_end_time = min(all_end_times) if all_end_times else duration
        bg_lunch_total = bg_lunch_pc * n_canteens
        bg_after_total = bg_after_pc * n_canteens

        data = []
        total_arrivals = 0
        total_served = 0
        waiting_times: list[float] = []
        rolling_waits: deque[float] = deque(maxlen=_ROLLING_WINDOW)
        service_rate = 1.0 / service_time

        for minute in range(duration):
            if self._should_stop(pause_event, stop_event):
                break

            bg_rate = self._background_rate(
                minute,
                first_end_time,
                pre_peak_minutes,
                bg_lunch_total,
                bg_after_total,
            )
            bg_arrivals = (
                int(np.random.poisson(bg_rate)) if bg_rate > 0 else 0
            )

            pulse_rate = pulse_rate_per_minute.get(minute, 0.0)
            pulse_arrivals = (
                int(np.random.poisson(pulse_rate)) if pulse_rate > 0 else 0
            )

            minute_arrivals = bg_arrivals + pulse_arrivals
            total_arrivals += minute_arrivals
            self._distribute_arrivals(
                queues, canteens, minute, minute_arrivals, canteen_totals
            )

            (
                queue_lengths,
                utilizations,
                seat_saturations,
                current_busiest,
                new_served,
            ) = self._process_canteens(
                minute,
                canteens,
                canteen_names,
                queues,
                windows_busy_until,
                waiting_times,
                rolling_waits,
                canteen_records,
                canteen_totals,
                service_rate,
            )
            total_served += new_served

            avg_wait = (
                round(sum(waiting_times) / len(waiting_times), 2)
                if waiting_times
                else 0.0
            )
            recent_wait = (
                round(sum(rolling_waits) / len(rolling_waits), 2)
                if rolling_waits
                else 0.0
            )
            avg_util = (
                round(sum(utilizations) / len(utilizations), 1) if utilizations else 0.0
            )
            avg_seat = (
                round(sum(seat_saturations) / len(seat_saturations), 1)
                if seat_saturations
                else 0.0
            )
            global_queue = sum(queue_lengths)

            data.append(
                {
                    "time": minute,
                    "minute_arrivals": minute_arrivals,
                    "burst_arrivals": pulse_arrivals,
                    "queue_length": global_queue,
                    "avg_waiting_time": avg_wait,
                    "recent_waiting_time": recent_wait,
                    "window_utilization": avg_util,
                    "seat_saturation": avg_seat,
                    "total_students_served": total_served,
                    "total_students_arrived": total_arrivals,
                    "busiest_canteen": current_busiest[0],
                }
            )

            if progress_callback is not None:
                progress_callback(
                    {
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
                    }
                )

            if tick_sleep:
                time.sleep(tick_sleep)

        result_df = pd.DataFrame(data)
        canteen_frames = {
            name: pd.DataFrame(records) for name, records in canteen_records.items()
        }
        meta = {
            "completed_minutes": int(len(result_df)),
            "requested_minutes": int(duration),
            "stopped_early": len(result_df) < duration,
            "total_arrivals": int(total_arrivals),
            "total_served": int(total_served),
            "peak_window": [int(first_end_time), int(first_end_time + pulse_spread)],
        }
        return result_df, canteen_frames, meta

    @staticmethod
    def _background_rate(
        minute: int,
        first_end_time: int,
        pre_peak_minutes: int,
        bg_lunch_total: float,
        bg_after_total: float,
    ) -> float:
        # Before any class ends: only the hour leading up to first dismissal has散客.
        if minute < first_end_time:
            if minute >= first_end_time - pre_peak_minutes:
                return bg_lunch_total
            return 0.0
        return bg_after_total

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
        windows_busy_until: list[list[float]],
        waiting_times: list[float],
        rolling_waits: deque,
        canteen_records: dict,
        canteen_totals: dict,
        service_rate: float,
    ) -> tuple[list, list, list, tuple, int]:
        """Process all canteens for one minute tick.

        Each window squeezes its idle time within [minute, minute+1) and may
        serve multiple students per tick when service_time < 1 minute.
        """
        queue_lengths = []
        utilizations = []
        seat_saturations = []
        current_busiest = ("", 0)
        served_delta = 0
        tick_end = minute + 1.0

        for index, canteen in enumerate(canteens):
            name = canteen_names[index]
            queue = queues[index]
            num_windows = max(1, int(canteen.get("windows", 1)))
            seats = max(1, int(canteen.get("seats", 1)))
            served_this_minute = 0
            busy_window_count = 0

            for window_index in range(num_windows):
                while queue and windows_busy_until[index][window_index] < tick_end:
                    arrival_minute = queue[0]
                    start_time = max(
                        float(windows_busy_until[index][window_index]),
                        float(arrival_minute),
                        float(minute),
                    )
                    if start_time >= tick_end:
                        break
                    queue.popleft()
                    wait_time = start_time - float(arrival_minute)
                    waiting_times.append(wait_time)
                    rolling_waits.append(wait_time)
                    service_duration = random.expovariate(service_rate)
                    windows_busy_until[index][window_index] = (
                        start_time + service_duration
                    )
                    served_this_minute += 1
                    served_delta += 1
                    canteen_totals[name]["served"] += 1

                if windows_busy_until[index][window_index] > minute:
                    busy_window_count += 1

            current_queue = len(queue)
            utilization = round((busy_window_count / num_windows) * 100, 1)
            seat_saturation = round(min(100.0, (current_queue / seats) * 100), 1)

            queue_lengths.append(current_queue)
            utilizations.append(utilization)
            seat_saturations.append(seat_saturation)

            if current_queue > current_busiest[1]:
                current_busiest = (name, current_queue)

            recent_wait = (
                round(sum(rolling_waits) / len(rolling_waits), 2)
                if rolling_waits
                else 0.0
            )
            canteen_records[name].append(
                {
                    "time": minute,
                    "queue_length": current_queue,
                    "served_this_minute": served_this_minute,
                    "served_total": canteen_totals[name]["served"],
                    "arrivals_total": canteen_totals[name]["arrivals"],
                    "window_utilization": utilization,
                    "seat_saturation": seat_saturation,
                    "recent_waiting_time": recent_wait,
                }
            )

        return queue_lengths, utilizations, seat_saturations, current_busiest, served_delta

    @staticmethod
    def _distribute_arrivals(
        queues, canteens, minute: int, count: int, canteen_totals: dict
    ):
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

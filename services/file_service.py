import os
import json
import csv
from typing import List, Dict

from pid.models import PIDSettings, SimulationState
from pid.controller import PIDController


class FileService:
    """
    Работа с файлами: профили, лог, состояние одного шага.
    """

    def save_profile(self, settings: PIDSettings, filename: str) -> None:
        profiles = []
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                profiles = json.load(f)

        new_profile = {
            "profile_name": settings.profile_name,
            "kp": settings.kp,
            "ki": settings.ki,
            "kd": settings.kd,
            "setpoint": settings.setpoint,
        }

        updated = False
        for p in profiles:
            if p.get("profile_name") == settings.profile_name:
                p.update(new_profile)
                updated = True
                break
        if not updated:
            profiles.append(new_profile)

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(profiles, f, ensure_ascii=False, indent=2)

    def load_first_profile(self, filename: str) -> dict:
        with open(filename, "r", encoding="utf-8") as f:
            profiles = json.load(f)
        if not profiles:
            return {}
        return profiles[0]

    def save_log_csv(self, filename: str, log_rows: List[Dict]) -> None:
        fieldnames = ["time", "pv", "setpoint", "error", "control", "P", "I", "D"]
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(log_rows)

    def save_one_step_state(
        self,
        filename: str,
        settings: PIDSettings,
        state: SimulationState,
        controller: PIDController,
    ) -> None:
        data = {
            "settings": {
                "profile_name": settings.profile_name,
                "kp": settings.kp,
                "ki": settings.ki,
                "kd": settings.kd,
                "setpoint": settings.setpoint,
            },
            "state": {
                "time": state.time,
                "pv": state.pv,
                "error": state.error,
                "control": state.control,
            },
            "controller": {
                "integral": controller.integral,
                "prev_error": controller.prev_error,
                "first_run": controller.first_run,
                "last_p": controller.last_p,
                "last_i": controller.last_i,
                "last_d": controller.last_d,
            },
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
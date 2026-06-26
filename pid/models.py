from dataclasses import dataclass

@dataclass
class PIDSettings:
    kp: float
    ki: float
    kd: float
    setpoint: float
    pv: float
    profile_name: str
    simulate_process: bool

@dataclass
class SimulationState:
        time: float
        pv: float
        error: float
        control: float
        is_running: bool
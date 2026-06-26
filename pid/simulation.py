from dataclasses import dataclass

from .models import PIDSettings, SimulationState
from .controller import PIDController


@dataclass
class SimulationConfig:
    process_gain: float = 1.0
    process_tau: float = 5.0
    init_pv: float = 0.0


class SimulationEngine:
    def __init__(self, config: SimulationConfig | None = None):
        self._config = config or SimulationConfig()
        self._settings: PIDSettings | None = None
        self._state: SimulationState | None = None
        self._controller: PIDController | None = None

    @property
    def settings(self) -> PIDSettings | None:
        return self._settings

    @property
    def state(self) -> SimulationState | None:
        return self._state

    @property
    def controller(self) -> PIDController | None:
        return self._controller

    def set_settings(self, settings: PIDSettings):
        self._settings = settings
        self._controller = PIDController(settings.kp, settings.ki, settings.kd)

    def reset(self):
        if self._settings is None:
            return
        self._state = SimulationState(
            time=0.0,
            pv=self._config.init_pv,
            error=self._settings.setpoint - self._config.init_pv,
            control=0.0,
            is_running=False,
        )
        if self._controller is not None:
            self._controller.reset()

    def step(self, dt: float) -> dict:
        """
        Один шаг симуляции.
        Если settings.simulate_process == True — моделируем апериодическое звено.
        Если False — pv остаётся неизменным (PID-only режим).
        """
        if self._settings is None or self._state is None or self._controller is None:
            raise RuntimeError("SimulationEngine: settings/state/controller не инициализированы")

        s = self._state
        c = self._controller
        cfg = self._config
        st = self._settings

        setpoint = st.setpoint
        error = setpoint - s.pv

        control = c.compute_control(error, dt)

        # --- вот тут развилка ---
        if st.simulate_process:
            # апериодическое звено первого порядка
            d_pv = (cfg.process_gain * control - s.pv) / cfg.process_tau
            pv_new = s.pv + d_pv * dt
        else:
            # PID-only режим: объект не моделируем, PV не меняется
            pv_new = s.pv
        # -------------------------

        time_new = s.time + dt

        self._state = SimulationState(
            time=time_new,
            pv=pv_new,
            error=error,
            control=control,
            is_running=s.is_running,
        )

        return {
            "time": time_new,
            "pv": pv_new,
            "setpoint": setpoint,
            "error": error,
            "control": control, # <-- это выход ПИД
            "P": c.last_p,
            "I": c.last_i,
            "D": c.last_d,
        }
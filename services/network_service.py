import socket
import json

from pid.models import PIDSettings, SimulationState
from pid.controller import PIDController


class NetworkService:
    """
    UDP-отправка данных симуляции.
    """

    def __init__(self):
        self.udp_socket: socket.socket | None = None
        self.enabled: bool = False

    def set_enabled(self, enabled: bool):
        self.enabled = enabled
        if not enabled and self.udp_socket is not None:
            try:
                self.udp_socket.close()
            finally:
                self.udp_socket = None

    def _ensure_socket(self):
        if self.udp_socket is None:
            self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_state(
        self,
        ip: str,
        port: int,
        state: SimulationState,
        settings: PIDSettings,
        controller: PIDController,
    ):
        if not self.enabled:
            return
        self._ensure_socket()
        payload = {
            "time": state.time,
            "pv": state.pv,
            "setpoint": settings.setpoint,
            "error": state.error,
            "control": state.control,
            "P": controller.last_p,
            "I": controller.last_i,
            "D": controller.last_d,
        }
        data = json.dumps(payload).encode("utf-8")
        self.udp_socket.sendto(data, (ip, port))
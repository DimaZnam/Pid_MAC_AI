class PIDController:
    """
    ПИД-регулятор.
    Хранит внутреннее состояние и значения P/I/D последнего шага.
    """

    def __init__(self, kp: float, ki: float, kd: float):
        self.kp = kp
        self.ki = ki
        self.kd = kd

        self.integral = 0.0
        self.prev_error = 0.0
        self.first_run = True

        self.last_p = 0.0
        self.last_i = 0.0
        self.last_d = 0.0

    def reset(self):
        self.integral = 0.0
        self.prev_error = 0.0
        self.first_run = True
        self.last_p = 0.0
        self.last_i = 0.0
        self.last_d = 0.0

    def compute_control(self, error: float, dt: float) -> float:
        p = self.kp * error

        self.integral += error * dt
        i = self.ki * self.integral

        if self.first_run:
            d = 0.0
            self.first_run = False
        else:
            derivative = (error - self.prev_error) / dt
            d = self.kd * derivative

        self.prev_error = error
        control = p + i + d

        self.last_p = p
        self.last_i = i
        self.last_d = d

        return control
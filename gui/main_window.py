# gui/main_window.py

import os

from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox

from gui.main_window_ui import MainWindowUI
from pid.models import PIDSettings
from pid.controller import PIDController
from pid.simulation import SimulationState
from services.file_service import FileService
from services.network_service import NetworkService
from services.sim_controller import SimulationController
from gui.pid_dashboard import PIDDashBoardWindow


class MainWindow(QMainWindow, MainWindowUI):
    def __init__(self):
        super().__init__()

        # Сервисы
        self.file_service = FileService()
        self.network_service = NetworkService()
        self.sim_controller = SimulationController(self)

        # GUI состояние
        self.dt: float = 0.1
        self.time_data: list[float] = []
        self.pv_data: list[float] = []
        self.sp_data: list[float] = []
        self.pid_output_data: list[float] = []
        self.p_data: list[float] = []
        self.i_data: list[float] = []
        self.d_data: list[float] = []
        self.log_rows: list[dict] = []

        self.one_step_filename = "one_step_state.json"
        self.dashboard_window: PIDDashBoardWindow | None = None

        # Инициализация UI
        self.setup_ui(self)

        # Подключаем сигналы
        self._connect_signals()

        # подписываемся на шаги симуляции
        self.sim_controller.step_done.connect(self.on_simulation_step_done)

    # ---------- Сигналы ----------

    def _connect_signals(self):
        self.start_sim_button.clicked.connect(self.on_start_sim_clicked)
        self.stop_sim_button.clicked.connect(self.on_stop_sim_clicked)
        self.step_button.clicked.connect(self.on_step_clicked)
        self.reset_button.clicked.connect(self.on_reset_clicked)

        self.save_profile_button.clicked.connect(self.on_save_profile_clicked)
        self.load_profile_button.clicked.connect(self.on_load_profile_clicked)
        self.save_log_button.clicked.connect(self.on_save_log_clicked)

        self.send_network_checkbox.stateChanged.connect(self.on_send_network_state_changed)
        self.open_dashboard_button.clicked.connect(self.on_open_dashboard_clicked)

    # ---------- Вспомогательные ----------

    def _collect_settings(self) -> PIDSettings:
        kp = self.kp_input.value()
        ki = self.ki_input.value()
        kd = self.kd_input.value()
        pv = self.pv_input.value()
        setpoint = self.setpoint_input.value()
        profile_name = self.profile_name_input.text() or "Без имени"
        simulate_process = self.simulate_process_checkbox.isChecked()
        return PIDSettings(
            kp=kp,
            ki=ki,
            kd=kd,
            pv=pv,
            setpoint=setpoint,
            profile_name=profile_name,
            simulate_process=simulate_process,
        )

    def _apply_settings_to_running_engine(self):
        """
        Обновляет настройки ПИД в уже работающем движке:
        - если движок не инициализирован — инициализирует и делает reset()
        - если уже работает — обновляет PIDSettings и kp/ki/kd контроллера
          без сброса состояния процесса (PV, time, интеграл).
        """
        engine = self.sim_controller.engine

        # если симуляция ещё не инициализирована, делаем обычную инициализацию
        if engine.state is None or engine.settings is None or engine.controller is None:
            settings = self._collect_settings()
            self.sim_controller.apply_settings(settings)
            engine.reset()
            self._reset_plot_data()
            state = engine.state
            controller = engine.controller
            self.time_data.append(state.time)
            self.pv_data.append(state.pv)
            self.sp_data.append(settings.setpoint)
            self.pid_output_data.append(0.0)
            self.p_data.append(0.0)
            self.i_data.append(0.0)
            self.d_data.append(0.0)

            self.pv_curve.setData(self.time_data, self.pv_data)
            self.sp_curve.setData(self.time_data, self.sp_data)
            self.PID_output_curve.setData(self.time_data, self.pid_output_data)
            self.p_curve.setData(self.time_data, self.p_data)
            self.i_curve.setData(self.time_data, self.i_data)
            self.d_curve.setData(self.time_data, self.d_data)

            self._update_settings_label(settings)
            self._update_state_label(state)
            self._update_controller_label(controller)
            self._update_pid_terms_label(controller)
            self._update_output_label(0.0)
            return

        # иначе обновляем только настройки и коэффициенты
        new_settings = self._collect_settings()

        engine._settings = PIDSettings(
            kp=new_settings.kp,
            ki=new_settings.ki,
            kd=new_settings.kd,
            pv=new_settings.pv,
            setpoint=new_settings.setpoint,
            profile_name=new_settings.profile_name,
            simulate_process=new_settings.simulate_process,
        )

        controller = engine.controller
        controller.kp = new_settings.kp
        controller.ki = new_settings.ki
        controller.kd = new_settings.kd


        # при необходимости можно сбросить интеграл:
        # controller.integral = 0.0
        # controller.prev_error = 0.0

        self._update_settings_label(engine.settings)

    def _reset_plot_data(self):
        self.time_data.clear()
        self.pv_data.clear()
        self.sp_data.clear()
        self.pid_output_data.clear()
        self.p_data.clear()
        self.i_data.clear()
        self.d_data.clear()
        self.log_rows.clear()

        self.pv_curve.setData([], [])
        self.sp_curve.setData([], [])
        self.PID_output_curve.setData([], [])
        self.p_curve.setData([], [])
        self.i_curve.setData([], [])
        self.d_curve.setData([], [])

    def _update_settings_label(self, settings: PIDSettings):
        text = (
            f"Профиль: {settings.profile_name} | "
            f"Kp={settings.kp:.3f}, Ki={settings.ki:.3f}, Kd={settings.kd:.3f}, "
            f"Setpoint={settings.setpoint:.3f}, dt={self.dt:.3f}s"
        )
        self.result_label.setText(text)

    def _update_state_label(self, state: SimulationState):
        text = (
            f"Состояние: t={state.time:.3f}, pv={state.pv:.3f}, "
            f"error={state.error:.3f}, control={state.control:.3f}, "
            f"running={state.is_running}"
        )
        self.state_label.setText(text)

    def _update_controller_label(self, controller: PIDController):
        text = (
            f"ПИД: integral={controller.integral:.3f}, prev_error={controller.prev_error:.3f}"
        )
        self.controller_label.setText(text)

    def _update_pid_terms_label(self, controller: PIDController):
        text = f"P={controller.last_p:.3f}, I={controller.last_i:.3f}, D={controller.last_d:.3f}"
        self.pid_terms_label.setText(text)

    def _update_output_label(self, control_value: float):
        self.pid_output_label.setText(f"Выход ПИД (u): {control_value:.3f}")



    # ---------- Симуляция ----------

    def on_start_sim_clicked(self):
        # Перед стартом всегда применяем текущие настройки из GUI,
        # но не сбрасываем состояние, если уже шли.
        self._apply_settings_to_running_engine()
        self.dt = max(self.dt_input.value(), 0.01)
        self.dt_input.setValue(self.dt)
        self.sim_controller.set_dt(self.dt)

        self.sim_controller.start()
        if self.sim_controller.engine.state is not None:
            self._update_state_label(self.sim_controller.engine.state)

    def on_stop_sim_clicked(self):
        self.sim_controller.stop()
        if self.sim_controller.engine.state is not None:
            self._update_state_label(self.sim_controller.engine.state)
        #self.controller_label.setText("ПИД: симуляция остановлена.")

    def on_reset_clicked(self):
        self.kp_input.setValue(2.0)
        self.ki_input.setValue(1.0)
        self.kd_input.setValue(1.0)
        self.setpoint_input.setValue(100.0)
        self.profile_name_input.clear()
        self.dt_input.setValue(0.1)


        self.sim_controller.stop()
        self.sim_controller.engine._settings = None
        self.sim_controller.engine._state = None
        if self.sim_controller.engine.controller:
            self.sim_controller.engine.controller.reset()

        self._reset_plot_data()
        self.result_label.setText("Введите параметры и нажмите 'Авто запуск' или 'Один шаг'.")
        self.state_label.setText("Состояние симуляции: не запущена.")
        self.controller_label.setText("ПИД: нет данных.")
        self.pid_terms_label.setText("P/I/D: ещё не считали.")
        self._update_output_label(0.0)

        if self.dashboard_window is not None:
            self.dashboard_window.sync_from_engine(self.sim_controller.engine)

    def on_step_clicked(self):
        # Перед шагом всегда применяем текущие настройки из GUI,
        # при первом шаге инициализация, дальше — обновление коэффициентов.
        self._apply_settings_to_running_engine()
        self.dt = max(self.dt_input.value(), 0.01)
        self.dt_input.setValue(self.dt)
        self.sim_controller.set_dt(self.dt)

        data = self.sim_controller.single_step()
        if data is not None:
            self.on_simulation_step_done(data)
            # сохранить состояние одного шага
            try:
                settings = self.sim_controller.engine.settings
                state = self.sim_controller.engine.state
                controller = self.sim_controller.engine.controller
                if settings and state and controller:
                    self.file_service.save_one_step_state(
                        self.one_step_filename, settings, state, controller
                    )
            except Exception as e:
                QMessageBox.warning(self, "Ошибка сохранения шага", str(e))

    def on_simulation_step_done(self, data: dict):
        self.log_rows.append(data)

        self.time_data.append(data["time"])
        self.pv_data.append(data["pv"])
        self.sp_data.append(data["setpoint"])
        self.pid_output_data.append(data["control"])
        self.p_data.append(data["P"])
        self.i_data.append(data["I"])
        self.d_data.append(data["D"])

        max_points = 500
        if len(self.time_data) > max_points:
            self.time_data = self.time_data[-max_points:]
            self.pv_data = self.pv_data[-max_points:]
            self.sp_data = self.sp_data[-max_points:]
            self.pid_output_data = self.pid_output_data[-max_points:]
            self.p_data = self.p_data[-max_points:]
            self.i_data = self.i_data[-max_points:]
            self.d_data = self.d_data[-max_points:]

        self.pv_curve.setData(self.time_data, self.pv_data)
        self.sp_curve.setData(self.time_data, self.sp_data)
        self.PID_output_curve.setData(self.time_data, self.pid_output_data)
        self.p_curve.setData(self.time_data, self.p_data)
        self.i_curve.setData(self.time_data, self.i_data)
        self.d_curve.setData(self.time_data, self.d_data)

        state = self.sim_controller.engine.state
        controller = self.sim_controller.engine.controller
        settings = self.sim_controller.engine.settings

        self._update_state_label(state)
        self._update_controller_label(controller)
        self._update_pid_terms_label(controller)
        self._update_output_label(data["control"])
        self._send_udp_packet(state, settings, controller)

        if self.dashboard_window is not None:
            self.dashboard_window.update_from_step(data, self.sim_controller.engine)


    # ---------- Сеть ----------

    def on_send_network_state_changed(self, state):
        enabled = bool(state)
        try:
            self.network_service.set_enabled(enabled)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка сети", str(e))
            self.send_network_checkbox.setChecked(False)

    def _send_udp_packet(self, state, settings, controller):
        if not self.network_service.enabled:
            return
        ip = self.ip_input.text().strip() or "127.0.0.1"
        port = self.port_input.value()
        try:
            self.network_service.send_state(ip, port, state, settings, controller)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка отправки по сети", str(e))
            self.send_network_checkbox.setChecked(False)
            self.network_service.set_enabled(False)


    # ---------- Профили и лог ----------

    def on_save_profile_clicked(self):
        settings = self._collect_settings()
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить профиль как...", os.getcwd(), "JSON files (*.json);;All files (*.*)"
        )
        if not filename:
            return
        try:
            self.file_service.save_profile(settings, filename)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка сохранения", str(e))

    def on_load_profile_clicked(self):
        filename, _ = QFileDialog.getOpenFileName(
            self, "Загрузить профиль", os.getcwd(), "JSON files (*.json);;All files (*.*)"
        )
        if not filename:
            return
        try:
            data = self.file_service.load_first_profile(filename)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка загрузки", str(e))
            return
        if not data:
            QMessageBox.information(self, "Пустой файл", "В файле нет профилей.")
            return
        self.profile_name_input.setText(str(data.get("profile_name", "")))
        self.kp_input.setValue(float(data.get("kp", 0.0)))
        self.ki_input.setValue(float(data.get("ki", 0.0)))
        self.kd_input.setValue(float(data.get("kd", 0.0)))
        self.setpoint_input.setValue(float(data.get("setpoint", 0.0)))

    def on_save_log_clicked(self):
        if not self.log_rows:
            QMessageBox.information(self, "Нет данных", "Лог пуст — ещё не было шагов.")
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, "Сохранить лог симуляции", os.getcwd(), "CSV files (*.csv);;All files (*.*)"
        )
        if not filename:
            return
        try:
            self.file_service.save_log_csv(filename, self.log_rows)
        except Exception as e:
            QMessageBox.warning(self, "Ошибка сохранения лога", str(e))

    # ---------- Dashboard ----------

    def on_open_dashboard_clicked(self):
        if self.dashboard_window is None:
            self.dashboard_window = PIDDashBoardWindow(self.sim_controller.engine)
        self.dashboard_window.show()
        self.dashboard_window.raise_()
        self.dashboard_window.activateWindow()
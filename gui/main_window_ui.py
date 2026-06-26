# gui/main_window_ui.py

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QDoubleSpinBox,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QCheckBox,
    QSpinBox,
    QFrame,
)
import pyqtgraph as pg

from utils.ui_debug import set_object_names_recursive


class MainWindowUI:
    """
    Чистый UI: создаёт все виджеты и layout'ы на переданном QMainWindow.
    Не содержит сервисов и логики PID.
    """

    def setup_ui(self, main_window):
        main_window.setWindowTitle("PID Simulator - PV/SP + P/I/D")
        main_window.resize(1300, 750)

        self.central_widget = QWidget()
        self.central_widget.setObjectName("centralwidget")
        main_window.setCentralWidget(self.central_widget)

        # ---------- Виджеты ----------

        # Параметры ПИД
        self.kp_input = QDoubleSpinBox()
        self.kp_input.setRange(-1000.0, 1000.0)
        self.kp_input.setDecimals(3)
        self.kp_input.setSingleStep(0.1)
        self.kp_input.setValue(2.0)

        self.ki_input = QDoubleSpinBox()
        self.ki_input.setRange(-1000.0, 1000.0)
        self.ki_input.setDecimals(3)
        self.ki_input.setSingleStep(0.1)
        self.ki_input.setValue(1.0)

        self.kd_input = QDoubleSpinBox()
        self.kd_input.setRange(-1000.0, 1000.0)
        self.kd_input.setDecimals(3)
        self.kd_input.setSingleStep(0.1)
        self.kd_input.setValue(1.0)

        self.pv_input = QDoubleSpinBox()
        self.pv_input.setRange(-10000.0, 10000.0)
        self.pv_input.setDecimals(3)
        self.pv_input.setSingleStep(1.0)
        self.pv_input.setValue(100.0)

        self.setpoint_input = QDoubleSpinBox()
        self.setpoint_input.setRange(-10000.0, 10000.0)
        self.setpoint_input.setDecimals(3)
        self.setpoint_input.setSingleStep(1.0)
        self.setpoint_input.setValue(100.0)

        self.profile_name_input = QLineEdit()
        self.profile_name_input.setPlaceholderText("Введите имя профиля")
        self.profile_name_input.setClearButtonEnabled(True)

        self.dt_input = QDoubleSpinBox()
        self.dt_input.setRange(0.01, 5.0)
        self.dt_input.setDecimals(3)
        self.dt_input.setSingleStep(0.01)
        self.dt_input.setValue(0.1)

        # Режим: модель или только ПИД
        self.simulate_process_checkbox = QCheckBox("Выбор между моделью и только ПИД-ом")
        self.simulate_process_checkbox.setChecked(True)

        # Кнопки
        self.start_sim_button = QPushButton("Работа в цикле")
        self.stop_sim_button = QPushButton("Стоп")
        self.step_button = QPushButton("Один шаг")
        self.reset_button = QPushButton("Сброс")

        self.save_profile_button = QPushButton("Сохранить профиль...")
        self.load_profile_button = QPushButton("Загрузить профиль...")
        self.save_log_button = QPushButton("Сохранить лог...")
        self.open_dashboard_button = QPushButton("Открыть PID dashboard")

        # Сеть (пока не в layout’ах)
        self.send_network_checkbox = QCheckBox("Отправлять данные по сети")
        self.ip_input = QLineEdit()
        self.ip_input.setText("127.0.0.1")
        self.port_input = QSpinBox()
        self.port_input.setRange(1, 65535)
        self.port_input.setValue(5005)

        # Текстовые метки
        self.title_label = QLabel("Титульный Заголовок. Привет, МИР!!!!")
        self.result_label = QLabel("Это: self.result_label")
        self.state_label = QLabel("Это: self.state_label")
        self.controller_label = QLabel("Это: self.controller_label")
        self.pid_terms_label = QLabel("P/I/D: ещё не считали.")
        self.pid_output_label = QLabel("Выход ПИД: ещё не считали.")
        self.pid_output_label.setStyleSheet(
            """
            font-size: 25pt;
            border: 1px solid red;
            """
        )

        # Верхний график PV/SP + выход ПИД
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground("w")
        self.plot_widget.setLabel("left", "PV / SP", units="percents")
        self.plot_widget.setLabel("bottom", "Time", units="s")
        self.plot_widget.addLegend()
        self.pv_curve = self.plot_widget.plot(
            [], [], pen=pg.mkPen("black", width=2), name="PV"
        )
        self.sp_curve = self.plot_widget.plot(
            [], [], pen=pg.mkPen("red", width=2), name="SP"
        )
        self.PID_output_curve = self.plot_widget.plot(
            [], [], pen=pg.mkPen("purple", width=2), name="PID_Output"
        )

        # Три нижних: P, I, D
        self.p_plot_widget = pg.PlotWidget()
        self.p_plot_widget.setBackground("w")
        self.p_plot_widget.setLabel("left", "P", units="percents")
        self.p_plot_widget.setLabel("bottom", "Time", units="s")
        self.p_plot_widget.addLegend()
        self.p_curve = self.p_plot_widget.plot(
            [], [], pen=pg.mkPen("black", width=2), name="P"
        )

        self.i_plot_widget = pg.PlotWidget()
        self.i_plot_widget.setBackground("w")
        self.i_plot_widget.setLabel("left", "I", units="percents")
        self.i_plot_widget.setLabel("bottom", "Time", units="s")
        self.i_plot_widget.addLegend()
        self.i_curve = self.i_plot_widget.plot(
            [], [], pen=pg.mkPen("black", width=2), name="I"
        )

        self.d_plot_widget = pg.PlotWidget()
        self.d_plot_widget.setBackground("w")
        self.d_plot_widget.setLabel("left", "D", units="percents")
        self.d_plot_widget.setLabel("bottom", "Time", units="s")
        self.d_plot_widget.addLegend()
        self.d_curve = self.d_plot_widget.plot(
            [], [], pen=pg.mkPen("black", width=2), name="D"
        )

        # ---------- Layout-ы ----------
        main_layout = QHBoxLayout()
        main_layout.setObjectName("main_layout")

        # Левая колонка
        left_layout = QVBoxLayout()
        left_layout.setObjectName("left_layout")

        # --- Титул в рамке ---
        sky = "#2271b3"

        title_frame = QFrame()
        title_frame.setFrameShape(QFrame.Box)
        title_frame.setStyleSheet(f"border: 2px solid {sky};")
        title_frame.setToolTip("title_block")

        title_layout = QVBoxLayout()
        title_layout.addWidget(self.title_label)
        title_frame.setLayout(title_layout)

        left_layout.addWidget(title_frame)

        # --- form_layout (параметры PID) в рамке ---
        form_layout = QFormLayout()
        form_layout.setObjectName("form_layout")
        form_layout.addRow("Profile", self.profile_name_input)

        form_layout.addRow("Kp", self.kp_input)
        form_layout.addRow("Ki", self.ki_input)
        form_layout.addRow("Kd", self.kd_input)
        form_layout.addRow("Process Value", self.pv_input)
        form_layout.addRow("Setpoint", self.setpoint_input)
        form_layout.addRow("dt", self.dt_input)
        form_layout.addRow("Модель или ПИД", self.simulate_process_checkbox)

        form_frame = QFrame()
        form_frame.setFrameShape(QFrame.Box)
        form_frame.setStyleSheet(f"border: 2px solid {sky};")
        form_frame.setToolTip("form_layout")
        form_frame.setLayout(form_layout)

        left_layout.addWidget(form_frame)

        # --- sim_buttons_layout в рамке ---
        sim_buttons_layout = QHBoxLayout()
        sim_buttons_layout.addWidget(self.start_sim_button)
        sim_buttons_layout.addWidget(self.stop_sim_button)

        sim_buttons_frame = QFrame()
        sim_buttons_frame.setFrameShape(QFrame.Box)
        sim_buttons_frame.setStyleSheet(f"border: 2px solid {sky};")
        sim_buttons_frame.setToolTip("sim_buttons_layout")
        sim_buttons_frame.setLayout(sim_buttons_layout)

        left_layout.addWidget(sim_buttons_frame)

        # --- step_reset_layout в рамке ---
        step_reset_layout = QHBoxLayout()
        step_reset_layout.addWidget(self.step_button)
        step_reset_layout.addWidget(self.reset_button)

        step_reset_frame = QFrame()
        step_reset_frame.setFrameShape(QFrame.Box)
        step_reset_frame.setStyleSheet(f"border: 2px solid {sky};")
        step_reset_frame.setToolTip("step_reset_layout")
        step_reset_frame.setLayout(step_reset_layout)

        left_layout.addWidget(step_reset_frame)

        # --- file_buttons_layout в рамке ---
        file_buttons_layout = QHBoxLayout()
        file_buttons_layout.addWidget(self.save_profile_button)
        file_buttons_layout.addWidget(self.load_profile_button)

        file_buttons_frame = QFrame()
        file_buttons_frame.setFrameShape(QFrame.Box)
        file_buttons_frame.setStyleSheet(f"border: 2px solid {sky};")
        file_buttons_frame.setToolTip("file_buttons_layout")
        file_buttons_frame.setLayout(file_buttons_layout)

        left_layout.addWidget(file_buttons_frame)

        # Сеть пока вырезана из layout’а
        """
        net_layout = QHBoxLayout()
        net_layout.addWidget(self.send_network_checkbox)
        net_layout.addWidget(QLabel("IP:"))
        net_layout.addWidget(self.ip_input)
        net_layout.addWidget(QLabel("Port:"))
        net_layout.addWidget(self.port_input)
        left_layout.addLayout(net_layout)
        """

        # --- dash_layout в рамке ---
        dash_layout = QHBoxLayout()
        dash_layout.addWidget(self.open_dashboard_button)
        # dash_layout.addWidget(self.save_log_button)

        dash_frame = QFrame()
        dash_frame.setFrameShape(QFrame.Box)
        dash_frame.setStyleSheet(f"border: 2px solid {sky};")
        dash_frame.setToolTip("dash_layout")
        dash_frame.setLayout(dash_layout)

        left_layout.addWidget(dash_frame)

        # --- блок P/I/D/выход в рамке ---
        pid_info_layout = QVBoxLayout()
        pid_info_layout.addWidget(self.pid_terms_label)
        pid_info_layout.addWidget(self.controller_label)
        pid_info_layout.addWidget(self.pid_output_label)

        pid_info_frame = QFrame()
        pid_info_frame.setFrameShape(QFrame.Box)
        pid_info_frame.setStyleSheet(f"border: 2px solid {sky};")
        pid_info_frame.setToolTip("pid_info_block")
        pid_info_frame.setLayout(pid_info_layout)

        left_layout.addWidget(pid_info_frame)

        # Итоговая левая панель
        self.left_panel = QWidget()
        self.left_panel.setObjectName("left_panel")
        self.left_panel.setLayout(left_layout)
        self.left_panel.setToolTip("left_layout")

        # Правая часть
        central_layout = QVBoxLayout()
        central_layout.setObjectName("central_layout")

        top_layout = QVBoxLayout()
        top_layout.addWidget(self.plot_widget)

        bottom_layout = QHBoxLayout()
        bottom_layout.addWidget(self.p_plot_widget)
        bottom_layout.addWidget(self.i_plot_widget)
        bottom_layout.addWidget(self.d_plot_widget)

        central_layout.addLayout(top_layout)
        central_layout.addLayout(bottom_layout, stretch=5)
        central_layout.addWidget(self.result_label)
        central_layout.addWidget(self.state_label)

        self.graph_panel = QWidget()
        self.graph_panel.setObjectName("graph_panel")
        self.graph_panel.setLayout(central_layout)
        self.graph_panel.setToolTip("central_layout")

        main_layout.addWidget(self.left_panel)
        main_layout.addWidget(self.graph_panel)

        self.central_widget.setLayout(main_layout)

        set_object_names_recursive(main_layout)

        # ---------- Стили ----------
        self._apply_styles()

    def _apply_styles(self):
        self.central_widget.setStyleSheet(
            """
            QWidget#centralwidget {
                background-color: #E5F0FF;
            }
            QWidget#left_panel {
                background-color: #F5FAFF;
                border: 2px solid #025669;
                border-radius: 8px;
            }
            QWidget#graph_panel {
                background-color: #FFFFFF;
                border: 2px solid #0066CC;
                border-radius: 8px;
            }
            QPushButton {
                padding: 10px 5px;
            }
            QPushButton:hover {
                background-color: #AAEEFF;
            }

            /* ==== QDoubleSpinBox ==== */
            QDoubleSpinBox {
                border: 2px solid #025669;
                border-radius: 4px;
                padding: 2px 4px;
                background-color: #FFFFFF;
                font-size: 14pt;
            }

            QDoubleSpinBox:hover {
                border: 2px solid #0066CC;
            }

            QDoubleSpinBox:disabled {
                background-color: #DDDDDD;
                color: #777777;
            }
            QDoubleSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: right top;
                width: 16px;
            }

            QDoubleSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: right bottom;
                width: 16px;
            }
            """
        )
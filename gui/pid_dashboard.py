from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel
import pyqtgraph as pg

from pid.simulation import SimulationEngine


class PIDDashBoardWindow(QMainWindow):
    """
    Простое второе окно: показывает текущие P/I/D и один график PV.
    """

    def __init__(self, engine: SimulationEngine, parent=None):
        super().__init__(parent)
        self.engine = engine

        self.setWindowTitle("PID Dashboard")
        self.resize(600, 400)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        self.info_label = QLabel("Dashboard: нет данных.")
        layout.addWidget(self.info_label)

        self.plot = pg.PlotWidget()
        self.plot.setBackground("w")
        self.plot.addLegend()
        self.pv_curve = self.plot.plot([], [], pen=pg.mkPen("blue", width=2), name="PV")
        layout.addWidget(self.plot)

        self.time_data: list[float] = []
        self.pv_data: list[float] = []

    def sync_from_engine(self, engine: SimulationEngine):
        """
        Полная синхронизация (например, после reset).
        """
        self.engine = engine
        self.time_data.clear()
        self.pv_data.clear()
        self.pv_curve.setData([], [])
        self._update_info_label()

    def update_from_step(self, step_data: dict, engine: SimulationEngine):
        """
        Обновление при каждом шаге симуляции.
        """
        self.engine = engine
        self.time_data.append(step_data["time"])
        self.pv_data.append(step_data["pv"])
        self.pv_curve.setData(self.time_data, self.pv_data)
        self._update_info_label()

    def _update_info_label(self):
        if not self.engine.controller or not self.engine.state:
            self.info_label.setText("Dashboard: нет данных.")
            return
        c = self.engine.controller
        s = self.engine.state
        text = (
            f"time={s.time:.2f}, pv={s.pv:.2f}, "
            f"P={c.last_p:.2f}, I={c.last_i:.2f}, D={c.last_d:.2f}"
        )
        self.info_label.setText(text)
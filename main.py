import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, 
                             QWidget, QVBoxLayout, QHBoxLayout, QPushButton)
from modules.inventory import InventoryWidget
from modules.hardware import HardwareWidget
from modules.software import SoftwareWidget
from modules.network import NetworkWidget
from modules.reports import ReportsWidget


class AuditorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Аудитор рабочего места")
        self.setGeometry(100, 100, 900, 650)

        # Создаём виджеты вкладок
        self.inventory_widget = InventoryWidget()
        self.hardware_widget = HardwareWidget()
        self.software_widget = SoftwareWidget()
        self.network_widget = NetworkWidget()
        self.reports_widget = ReportsWidget(
            self.inventory_widget,
            self.hardware_widget,
            self.software_widget,
            self.network_widget
        )

        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.addTab(self.inventory_widget, "Информация о ПК")
        self.tabs.addTab(self.hardware_widget, "Проверка оборудования")
        self.tabs.addTab(self.software_widget, "Проверка ПО")
        self.tabs.addTab(self.network_widget, "Проверка сети")
        self.tabs.addTab(self.reports_widget, "Сформировать отчёт")

        # Кнопка выхода
        self.exit_button = QPushButton("Выход")
        self.exit_button.clicked.connect(self.close)

        # Основной layout
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.tabs)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.exit_button)
        main_layout.addLayout(button_layout)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # Создаём папку для отчётов, если её нет
        if not os.path.exists("reports"):
            os.makedirs("reports")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AuditorWindow()
    window.show()
    sys.exit(app.exec_())
import platform
import subprocess
import re
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QPushButton, 
                             QTextEdit, QApplication)
from PyQt5.QtCore import Qt


class NetworkWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.check_button = QPushButton("Проверить сеть")
        self.check_button.clicked.connect(self.run_checks)
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.layout.addWidget(self.check_button)
        self.layout.addWidget(self.result_text)
        self.setLayout(self.layout)
        self.results = {}

    def run_checks(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.results = {
                "internet": self.check_internet(),
                "site_access": self.check_site_reachability("www.vsevolodtobinson.ru"),
                "ping": self.measure_ping("www.vsevolodtobinson.ru")
            }
            self.display_results()
        finally:
            QApplication.restoreOverrideCursor()

    def check_internet(self):
        """Проверяет доступ к интернету (пинг до 8.8.8.8)"""
        return self.ping_host("8.8.8.8", count=2) is not None

    def check_site_reachability(self, host):
        """Проверяет доступность сайта (пинг)"""
        return self.ping_host(host, count=2) is not None

    def measure_ping(self, host, count=4):
        """Измеряет средний пинг до хоста в мс. Возвращает float или None"""
        result = self.ping_host(host, count=count)
        if result is not None:
            return round(result, 2)
        return None

    def ping_host(self, host, count=4):
        """Выполняет ping и возвращает среднее время в мс, либо None если недоступен"""
        param = "-n" if platform.system().lower() == "windows" else "-c"
        cmd = ["ping", param, str(count), host]
        try:
            output = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if output.returncode != 0:
                return None
            stdout = output.stdout
            # Парсинг среднего времени
            if platform.system().lower() == "windows":
                # Строка вида "Приблизительное время приема-передачи в мс: 25"
                match = re.search(r"время.*=\s*(\d+)", stdout, re.IGNORECASE)
                if match:
                    return float(match.group(1))
                # Альтернативный паттерн для английской Windows
                match = re.search(r"Average = (\d+)ms", stdout, re.IGNORECASE)
                if match:
                    return float(match.group(1))
            else:
                # Linux: "rtt min/avg/max/mdev = 10.234/12.345/14.567/1.234 ms"
                match = re.search(r"rtt.*=\s*([\d\.]+)/([\d\.]+)/([\d\.]+)", stdout)
                if match:
                    return float(match.group(2))  # среднее
        except Exception:
            return None
        return None

    def display_results(self):
        text = "Результаты сетевых проверок:\n\n"
        text += f"Доступ в интернет: {'Да' if self.results['internet'] else 'Нет'}\n"
        text += f"Доступ к www.vsevolodtobinson.ru: {'Да' if self.results['site_access'] else 'Нет'}\n"
        ping_val = self.results['ping']
        if ping_val is not None:
            text += f"Средний пинг до www.vsevolodtobinson.ru: {ping_val} мс\n"
        else:
            text += "Средний пинг: не определён (хост недоступен)\n"
        self.result_text.setText(text)

    def get_data(self):
        return self.results
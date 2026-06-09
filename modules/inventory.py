import platform
import socket
import psutil
import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit


class InventoryWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.layout.addWidget(self.text_area)
        self.setLayout(self.layout)
        self.collect_info()

    def collect_info(self):
        """Собирает системную информацию и отображает её"""
        info = []

        # ОС и имя
        os_name = platform.system()
        os_release = platform.release()
        os_version = platform.version()
        hostname = socket.gethostname()
        username = os.getlogin() if hasattr(os, 'getlogin') else platform.uname().user

        info.append(f"Операционная система: {os_name} {os_release}")
        info.append(f"Версия ОС: {os_version}")
        info.append(f"Имя компьютера: {hostname}")
        info.append(f"Имя пользователя: {username}")

        # Процессор
        try:
            cpu_brand = platform.processor()
            if not cpu_brand:
                cpu_brand = "Не определено"
            cpu_cores = psutil.cpu_count(logical=True)
            cpu_freq = psutil.cpu_freq()
            freq_text = f"{cpu_freq.current:.0f} МГц" if cpu_freq else "Не определена"
            info.append(f"Процессор: {cpu_brand}")
            info.append(f"  - Ядер (логических): {cpu_cores}")
            info.append(f"  - Текущая частота: {freq_text}")
        except Exception as e:
            info.append(f"Процессор: ошибка получения данных ({e})")

        # ОЗУ
        try:
            mem = psutil.virtual_memory()
            total_gb = mem.total / (1024 ** 3)
            available_gb = mem.available / (1024 ** 3)
            info.append(f"ОЗУ: {total_gb:.2f} ГБ всего, {available_gb:.2f} ГБ доступно")
        except Exception as e:
            info.append(f"ОЗУ: ошибка получения данных ({e})")

        # Диск (системный)
        try:
            if platform.system() == "Windows":
                disk_path = "C:\\"
            else:
                disk_path = "/"
            disk_usage = psutil.disk_usage(disk_path)
            free_gb = disk_usage.free / (1024 ** 3)
            total_gb = disk_usage.total / (1024 ** 3)
            info.append(f"Свободное место на системном диске ({disk_path}): {free_gb:.2f} ГБ из {total_gb:.2f} ГБ")
        except Exception as e:
            info.append(f"Диск: ошибка получения данных ({e})")

        self.text_area.setText("\n".join(info))

    def get_data(self):
        """Возвращает собранную информацию в виде словаря"""
        return {"system_info": self.text_area.toPlainText()}
import platform
import socket
import psutil
import os
import subprocess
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
        info = []

        # Определяем ОС и версию дистрибутива
        os_name = platform.system()
        kernel_version = platform.release()  # версия ядра (Linux) или номер сборки (Windows)

        if os_name == "Windows":
            # Windows: platform.release() возвращает версию ОС (10, 11)
            os_full = f"Windows {platform.release()}"
            os_version = platform.version()  # подробная сборка
        else:
            # Linux: читаем /etc/os-release для получения имени и версии дистрибутива
            os_full, os_version = self.get_linux_distro()
        
        hostname = socket.gethostname()
        username = os.getlogin() if hasattr(os, 'getlogin') else platform.uname().user

        info.append(f"Операционная система: {os_full}")
        info.append(f"Версия ОС: {os_version}")
        info.append(f"Версия ядра: {kernel_version}")   # <-- новая строка
        info.append(f"Имя компьютера: {hostname}")
        info.append(f"Имя пользователя: {username}")

        # Процессор
        cpu_model = self.get_cpu_model()
        cpu_cores = psutil.cpu_count(logical=True)
        cpu_freq = psutil.cpu_freq()
        freq_text = f"{cpu_freq.current:.0f} МГц" if cpu_freq else "Не определена"
        info.append(f"Процессор: {cpu_model if cpu_model else 'Не определён'}")
        info.append(f"  - Ядер (логических): {cpu_cores}")
        info.append(f"  - Текущая частота: {freq_text}")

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
            if os_name == "Windows":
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

    def get_linux_distro(self):
        """Возвращает (название дистрибутива, версию) для Linux."""
        try:
            with open("/etc/os-release", "r") as f:
                lines = f.read().splitlines()
            name = ""
            version = ""
            for line in lines:
                if line.startswith("PRETTY_NAME="):
                    pretty = line.split("=", 1)[1].strip('"')
                    # Пытаемся разделить на имя и версию
                    import re
                    match = re.match(r"^([A-Za-z\s]+?)\s+([\d\.]+)", pretty)
                    if match:
                        name = match.group(1).strip()
                        version = match.group(2)
                    else:
                        name = pretty
                        version = "Неизвестно"
                    break
                elif line.startswith("NAME="):
                    name = line.split("=", 1)[1].strip('"')
                elif line.startswith("VERSION_ID="):
                    version = line.split("=", 1)[1].strip('"')
                elif line.startswith("VERSION=") and not version:
                    version = line.split("=", 1)[1].strip('"')
            if not name:
                name = "Linux"
            if not version:
                version = platform.release()  # fallback к версии ядра
            return name, version
        except Exception:
            return "Linux", platform.release()

    def get_cpu_model(self):
        """Возвращает модель процессора."""
        if platform.system() == "Windows":
            proc = platform.processor()
            if proc:
                return proc
            # fallback: через wmic
            try:
                output = subprocess.check_output("wmic cpu get name", shell=True, text=True)
                lines = output.splitlines()
                for line in lines:
                    if "Name" not in line and line.strip():
                        return line.strip()
            except:
                pass
            return "Не определён"
        else:
            # Linux: читаем /proc/cpuinfo
            try:
                with open("/proc/cpuinfo", "r") as f:
                    for line in f:
                        if "model name" in line:
                            return line.split(":", 1)[1].strip()
                        elif "Processor" in line:  # для некоторых ARM
                            return line.split(":", 1)[1].strip()
            except:
                pass
            return "Не определён"

    def get_data(self):
        return {"system_info": self.text_area.toPlainText()}
import platform
import os
import subprocess
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QPushButton, 
                             QTextEdit, QApplication)
from PyQt5.QtCore import Qt          # <-- добавлено


class SoftwareWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.check_button = QPushButton("Проверить наличие ПО")
        self.check_button.clicked.connect(self.run_check)
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.layout.addWidget(self.check_button)
        self.layout.addWidget(self.result_text)
        self.setLayout(self.layout)
        self.results = {}

    def run_check(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.results = self.check_software()
            self.display_results()
        finally:
            QApplication.restoreOverrideCursor()

    def check_software(self):
        os_type = platform.system()
        results = {}

        if os_type == "Windows":
            # Windows: проверка по путям
            results["Google Chrome"] = self._check_windows_program(
                ["C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                 "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"]
            )
            results["Microsoft Office"] = self._check_windows_program(
                ["C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE",
                 "C:\\Program Files (x86)\\Microsoft Office\\root\\Office16\\WINWORD.EXE"]
            ) or self._check_windows_program(["C:\\Program Files\\LibreOffice\\program\\soffice.exe"])
            results["Adobe Reader"] = self._check_windows_program(
                ["C:\\Program Files (x86)\\Adobe\\Acrobat Reader DC\\Reader\\AcroRd32.exe"]
            )
            results["7-Zip"] = self._check_windows_program(
                ["C:\\Program Files\\7-Zip\\7z.exe", "C:\\Program Files (x86)\\7-Zip\\7z.exe"]
            )
            results["Python"] = self._check_windows_program(
                ["C:\\Python3*\\python.exe"], use_wildcard=True
            ) or self._check_in_path("python")

        else:  # Linux (Alt Linux и другие)
            results["Google Chrome / Chromium"] = self._check_linux_command("google-chrome") or \
                                                  self._check_linux_command("chromium-browser")
            results["Microsoft Office (LibreOffice)"] = self._check_linux_command("libreoffice") or \
                                                        self._check_linux_command("soffice")
            results["Adobe Reader"] = self._check_linux_command("acroread")
            results["7-Zip"] = self._check_linux_command("7z") or self._check_linux_command("p7zip")
            results["Python"] = self._check_linux_command("python3") or self._check_linux_command("python")

        return results

    # Вспомогательные методы для Windows
    def _check_windows_program(self, paths, use_wildcard=False):
        import glob
        for path in paths:
            if use_wildcard:
                matches = glob.glob(path)
                if matches:
                    return True
            else:
                if os.path.exists(path):
                    return True
        return False

    def _check_in_path(self, exe_name):
        for path in os.environ["PATH"].split(os.pathsep):
            full_path = os.path.join(path, exe_name + ".exe")
            if os.path.exists(full_path):
                return True
        return False

    # Вспомогательные методы для Linux
    def _check_linux_command(self, cmd):
        try:
            subprocess.run(["which", cmd], capture_output=True, check=True)
            return True
        except subprocess.CalledProcessError:
            return False

    def display_results(self):
        text = "Результаты проверки наличия ПО:\n\n"
        for prog, found in self.results.items():
            status = "✓ Установлено" if found else "✗ Не установлено"
            text += f"{prog}: {status}\n"
        self.result_text.setText(text)

    def get_data(self):
        return self.results
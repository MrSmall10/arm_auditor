import os
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QPushButton, 
                             QMessageBox, QTextEdit)


class ReportsWidget(QWidget):
    def __init__(self, inv_widget, hw_widget, sw_widget, net_widget):
        super().__init__()
        self.inv_widget = inv_widget
        self.hw_widget = hw_widget
        self.sw_widget = sw_widget
        self.net_widget = net_widget

        self.layout = QVBoxLayout()
        self.generate_button = QPushButton("Сформировать отчёт")
        self.generate_button.clicked.connect(self.generate_report)
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.layout.addWidget(self.generate_button)
        self.layout.addWidget(self.preview)
        self.setLayout(self.layout)

    def generate_report(self):
        # Собираем данные со всех вкладок
        inv_data = self.inv_widget.get_data()
        hw_data = self.hw_widget.get_data()
        sw_data = self.sw_widget.get_data()
        net_data = self.net_widget.get_data()

        # Формируем текст отчёта
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("ОТЧЁТ АУДИТОРА РАБОЧЕГО МЕСТА")
        report_lines.append(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 60 + "\n")

        # 1. Информация о ПК
        report_lines.append("1. ИНФОРМАЦИЯ О СИСТЕМЕ")
        report_lines.append("-" * 40)
        report_lines.append(inv_data.get("system_info", "Нет данных"))
        report_lines.append("")

        # 2. Оборудование
        report_lines.append("2. ПРОВЕРКА ОБОРУДОВАНИЯ")
        report_lines.append("-" * 40)
        for question, answer in hw_data.items():
            report_lines.append(f"{question} {answer}")
        report_lines.append("")

        # 3. Программное обеспечение
        report_lines.append("3. НАЛИЧИЕ ПРОГРАММНОГО ОБЕСПЕЧЕНИЯ")
        report_lines.append("-" * 40)
        for prog, present in sw_data.items():
            status = "Установлено" if present else "Не установлено"
            report_lines.append(f"{prog}: {status}")
        report_lines.append("")

        # 4. Сеть
        report_lines.append("4. ПРОВЕРКА СЕТИ")
        report_lines.append("-" * 40)
        report_lines.append(f"Доступ в интернет: {'Да' if net_data.get('internet') else 'Нет'}")
        report_lines.append(f"Доступ к www.vsevolodtobinson.ru: {'Да' if net_data.get('site_access') else 'Нет'}")
        ping_val = net_data.get('ping')
        if ping_val is not None:
            report_lines.append(f"Средний пинг: {ping_val} мс")
        else:
            report_lines.append("Средний пинг: не определён")
        report_lines.append("")

        report_lines.append("=" * 60)
        report_lines.append("Конец отчёта")

        report_text = "\n".join(report_lines)

        # Показываем предпросмотр
        self.preview.setText(report_text)

        # Сохраняем в файл
        report_path = os.path.join("reports", "report1.txt")
        try:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report_text)
            QMessageBox.information(self, "Успех", f"Отчёт сохранён в файл:\n{report_path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить отчёт:\n{str(e)}")

    def get_data(self):
        # Этот метод нужен для единообразия, но в данном виджете он не используется другими
        return {}
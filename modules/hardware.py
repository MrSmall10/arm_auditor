from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGroupBox, 
                             QCheckBox, QLabel, QPushButton, QHBoxLayout)
from PyQt5.QtCore import Qt


class HardwareWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.checks = {}
        
        main_layout = QVBoxLayout()

        # Группа чеклиста
        group = QGroupBox("Чеклист исправности оборудования")
        group_layout = QVBoxLayout()

        questions = [
            "Монитор исправен?",
            "Клавиатура исправна?",
            "Мышь исправна?",
            "USB порты работают?"
        ]

        for q in questions:
            cb = QCheckBox(q)
            self.checks[q] = cb
            group_layout.addWidget(cb)

        group.setLayout(group_layout)
        main_layout.addWidget(group)

        # Кнопка "Результат" и отображение процента
        self.result_button = QPushButton("Результат")
        self.result_button.clicked.connect(self.show_result)
        self.percent_label = QLabel("Готовность оборудования: не рассчитано")
        self.percent_label.setAlignment(Qt.AlignCenter)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.result_button)
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        main_layout.addWidget(self.percent_label)
        main_layout.addStretch()
        
        self.setLayout(main_layout)

    def show_result(self):
        """Вычисляет и отображает процент исправного оборудования"""
        total = len(self.checks)
        if total == 0:
            percent = 0
        else:
            checked = sum(1 for cb in self.checks.values() if cb.isChecked())
            percent = (checked / total) * 100
        
        self.percent_label.setText(f"Готовность оборудования: {percent:.1f}% ({checked} из {total})")

    def get_data(self):
        """Возвращает словарь с ответами пользователя"""
        result = {}
        for question, checkbox in self.checks.items():
            result[question] = "Да" if checkbox.isChecked() else "Нет"
        return result
import sys
import json
import os
import datetime
import calendar
from PyQt6.QtWidgets import (QApplication, QGridLayout, QWidget, QPushButton, QLabel,
                             QHBoxLayout, QVBoxLayout, QLineEdit, QListWidget, QProgressBar,
                             QMessageBox, QListWidgetItem)
from PyQt6.QtCore import Qt, pyqtSignal

class TodoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список дел")
        self.resize(480, 430)
        
        self.current_date = datetime.date.today().strftime("%Y-%m-%d")
        self.filename = 'tasks.json'
        self.tasks_data = self.load_data()
        
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)
        
        # Метка текущей даты
        self.date_label = QLabel(f"Задачи на: {self.current_date}")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #2c3e50;")
        root.addWidget(self.date_label)
        
        row = QHBoxLayout()
        self.edit = QLineEdit(placeholderText="Новая задача…")
        self.edit.setClearButtonEnabled(True)
        self.btn_add = QPushButton("Добавить")
        self.btn_add.setObjectName("primary")
        row.addWidget(self.edit, 1)
        row.addWidget(self.btn_add)
        root.addLayout(row)
        
        self.list = QListWidget()
        self.list.setAlternatingRowColors(True)
        root.addWidget(self.list, 1)
        
        self.bar = QProgressBar()
        root.addWidget(self.bar)
        
        bottom = QHBoxLayout()
        self.info = QLabel("Пока пусто")
        self.btn_del = QPushButton("Удалить выбранную")
        bottom.addWidget(self.info)
        bottom.addStretch()
        bottom.addWidget(self.btn_del)
        root.addLayout(bottom)
        
        self.btn_add.clicked.connect(self.add_task)
        self.edit.returnPressed.connect(self.add_task)
        self.btn_del.clicked.connect(self.remove_task)
        self.list.itemChanged.connect(self.save_current_tasks_to_memory)
        
        self.load_tasks_for_current_date()

    def load_tasks_for_current_date(self):
        """Загружает задачи из памяти в список для текущей выбранной даты"""
        self.list.blockSignals(True)
        self.list.clear()
        
        for task in self.tasks_data.get(self.current_date, []):
            item = QListWidgetItem(task['text'])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked if task['checked'] else Qt.CheckState.Unchecked)
            self.list.addItem(item)
            
        self.list.blockSignals(False)
        self.update_stats()
        self.date_label.setText(f"Задачи на: {self.current_date}")

    def switch_date(self, new_date_str):
        """Метод переключения на другую дату (вызывается из календаря)"""
        if new_date_str == self.current_date:
            return
            
        self.save_current_tasks_to_memory()
        self.current_date = new_date_str
        self.load_tasks_for_current_date()

    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, Exception):
                return {}
        return {}

    def save_current_tasks_to_memory(self):
        tasks = []
        for i in range(self.list.count()):
            item = self.list.item(i)
            tasks.append({
                'text': item.text(),
                'checked': item.checkState() == Qt.CheckState.Checked
            })
        
        self.tasks_data[self.current_date] = tasks
        
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.tasks_data, f, ensure_ascii=False, indent=4)

    def add_task(self):
        text = self.edit.text().strip()
        if not text:
            QMessageBox.warning(self, "Пусто", "Введите текст задачи")
            return
        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(Qt.CheckState.Unchecked)
        self.list.addItem(item)
        self.edit.clear()
        self.update_stats()
        self.save_current_tasks_to_memory()

    def remove_task(self):
        row = self.list.currentRow()
        if row < 0:
            QMessageBox.information(self, "Выбор", "Сначала выберите задачу")
            return
        self.list.takeItem(row)
        self.update_stats()
        self.save_current_tasks_to_memory()

    def update_stats(self):
        total = self.list.count()
        done = sum(1 for i in range(total) if self.list.item(i).checkState() == Qt.CheckState.Checked)
        self.bar.setValue(int(done / total * 100) if total else 0)
        self.info.setText(f"Готово {done} из {total}")


class Callendar(QWidget):
    dateSelected = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        # Инициализируем текущим месяцем
        today = datetime.date.today()
        self.current_year = today.year
        self.current_month = today.month
        
        self._build_ui()
        self.render_calendar()

    def _build_ui(self):
        """Создает статичный интерфейс календаря (кнопки и заголовок)"""
        main_layout = QVBoxLayout(self)
        
        # Верхняя панель с навигацией
        nav_layout = QHBoxLayout()
        self.btn_prev = QPushButton("<")
        self.btn_next = QPushButton(">")
        self.lbl_month_year = QLabel()
        self.lbl_month_year.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_month_year.setStyleSheet("font-weight: bold; font-size: 16px;")
        
        nav_layout.addWidget(self.btn_prev)
        nav_layout.addWidget(self.lbl_month_year, 1)
        nav_layout.addWidget(self.btn_next)
        main_layout.addLayout(nav_layout)
        
        # Дни недели
        days_layout = QHBoxLayout()
        days_of_week = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for day in days_of_week:
            day_label = QLabel(day)
            day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            day_label.setStyleSheet("font-weight: bold;")
            days_layout.addWidget(day_label)
        main_layout.addLayout(days_layout)
        
        # Сетка для дат (будет пересоздаваться)
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        main_layout.addWidget(self.grid_container)
        
        # Подключение сигналов кнопок
        self.btn_prev.clicked.connect(self.prev_month)
        self.btn_next.clicked.connect(self.next_month)

    def render_calendar(self):
        """Очищает и заново строит сетку дат для текущего месяца/года"""
        # Очищаем старую сетку
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        # Обновляем заголовок
        month_name = datetime.date(self.current_year, self.current_month, 1).strftime("%B %Y")
        # Делаем первую букву заглавной для русского языка
        self.lbl_month_year.setText(month_name.capitalize())
        
        # Получаем данные о месяце
        cal = calendar.monthcalendar(self.current_year, self.current_month)
        
        today = datetime.date.today()
        
        for week_idx, week in enumerate(cal):
            for day_idx, day in enumerate(week):
                if day == 0:
                    continue # Пустые ячейки в начале/конце месяца
                
                btn = QPushButton(str(day))
                real_date = datetime.date(self.current_year, self.current_month, day)
                date_str = real_date.strftime("%Y-%m-%d")
                
                # Подсветка сегодняшнего дня
                if real_date == today:
                    btn.setStyleSheet("background-color: #3498db; color: white; font-weight: bold; border-radius: 4px;")
                else:
                    btn.setStyleSheet("border-radius: 4px;")
                    
                # При клике отправляем сигнал с полной датой
                btn.clicked.connect(lambda checked, d=date_str: self.dateSelected.emit(d))
                
                self.grid_layout.addWidget(btn, week_idx, day_idx)

    def prev_month(self):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.render_calendar()

    def next_month(self):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.render_calendar()


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Календарь и Задачи")
        self.resize(950, 500)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        self.calendar = Callendar()
        self.todo = TodoApp()
        
        # Связываем выбор даты в календаре с обновлением списка задач
        self.calendar.dateSelected.connect(self.todo.switch_date)
        
        layout.addWidget(self.calendar)
        layout.addWidget(self.todo)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())
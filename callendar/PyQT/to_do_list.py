# todo.py — python todo.py
import sys
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QListWidget, QListWidgetItem,
                             QProgressBar, QLabel, QMessageBox)

QSS = """
QWidget { background: #1e1f22; color: #e6e6e6; font-size: 13px; }
QLineEdit { background: #2b2d30; border: 1px solid #3d3f43; border-radius: 6px; padding: 6px 8px; }
QLineEdit:focus { border: 1px solid #3d7ebf; }
QPushButton { background: #2b2d30; border: 1px solid #3d3f43; border-radius: 6px; padding: 6px 14px; }
QPushButton:hover { background: #34373b; }
QPushButton#primary { background: #3d7ebf; border: none; color: white; font-weight: 600; }
QListWidget { background: #26282b; alternate-background-color: #2b2d30;
              border: 1px solid #3d3f43; border-radius: 6px; padding: 4px; }
QListWidget::item { padding: 6px; }
QListWidget::item:selected { background: #3d7ebf; color: white; }
QProgressBar { background: #2b2d30; border: 1px solid #3d3f43; border-radius: 6px;
               text-align: center; height: 16px; }
QProgressBar::chunk { background: #3d7ebf; border-radius: 5px; }
"""


class TodoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Список дел")
        self.resize(480, 430)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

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

        # сигналы
        self.btn_add.clicked.connect(self.add_task)
        self.edit.returnPressed.connect(self.add_task)
        self.btn_del.clicked.connect(self.remove_task)
        self.list.itemChanged.connect(lambda _: self.update_stats())
        self.update_stats()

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

    def remove_task(self):
        row = self.list.currentRow()
        if row < 0:
            QMessageBox.information(self, "Выбор", "Сначала выберите задачу")
            return
        self.list.takeItem(row)
        self.update_stats()

    def update_stats(self):
        total = self.list.count()
        done = sum(self.list.item(i).checkState() == Qt.CheckState.Checked
                   for i in range(total))
        self.bar.setValue(int(done / total * 100) if total else 0)
        self.info.setText(f"Готово {done} из {total}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    w = TodoApp()
    w.show()
    sys.exit(app.exec())
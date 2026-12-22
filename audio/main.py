import sys
import json
import os
import datetime
import calendar
from PyQt6.QtWidgets import (QApplication, QGridLayout, QWidget, QPushButton, QLabel,
                             QHBoxLayout, QVBoxLayout, QLineEdit, QListWidget, QProgressBar,
                             QMessageBox, QListWidgetItem, QSlider)
from PyQt6.QtCore import Qt, pyqtSignal

class AudioPlayer (QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Player')
        self.resize(1200, 700)
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)

        

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = AudioPlayer()
    w.show()
    sys.exit(app.exec())
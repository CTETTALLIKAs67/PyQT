"""Раскладка окна музыкального плеера на PyQt (по прилагаемому макету).

    ┌───────────┬────────────────────────────────┬─────────┐
    │ Главная   │  [ ПОИСК ..................... ]│  ┌────┐ │
    │           │  [■]                           │  │    │ │
    │ ──────────│  [■]                          │  │    │ │
    │ Плейлисты │  [■] ...                      │  └────┘ │
    ├───────────┴────────────────────────────────┴─────────┤
    │ [■] Название трека      ◀   (▶)   ▶      Громкость   │
    │    Автор            ════════════════════  ────────   │
    │                     0:00                 0:00       │
    ════════════════════════════════════════════════════════

Идея простая: окно делится вложенными компоновщиками (QVBoxLayout / QHBoxLayout),
доли задаются stretch-факторами, а разделительные линии — это тонкие QFrame.

    QVBoxLayout (окно)
    ├─ QHBoxLayout, stretch 1        ← верхняя зона
    │   ├─ панель «навигация»,  20
    │   ├─ вертикальная линия
    │   ├─ панель «поиск»,      55
    │   ├─ вертикальная линия
    │   └─ панель «обложка»,   25
    ├─ горизонтальная линия
    ├─ панель плеера (фиксированная высота)
    └─ тёмная полоса

Запуск:  python music_player_layout.py
Работает и с PyQt5, и с PyQt6 — подхватывается то, что установлено.
"""

import sys

try:  # сначала пробуем PyQt6 ...
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import (
        QApplication,
        QFrame,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QPushButton,
        QScrollArea,
        QSizePolicy,
        QSlider,
        QToolButton,
        QVBoxLayout,
        QWidget,
    )
except ImportError:  # ... а если его нет — берём PyQt5
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import (
        QApplication,
        QFrame,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QPushButton,
        QScrollArea,
        QSizePolicy,
        QSlider,
        QToolButton,
        QVBoxLayout,
        QWidget,
    )

LINE = "#9e9e9e"  # цвет разделительных линий
STUB = "#bdbdbd"  # рамка «заглушек»-обложек
MARGIN = 12  # отступ от края панели до содержимого


def h_line() -> QFrame:
    """Горизонтальная линия-разделитель толщиной 1 px."""
    line = QFrame()
    line.setObjectName("h_line")
    line.setFixedHeight(1)
    line.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
    line.setStyleSheet(f"background-color: {LINE};")
    return line


def v_line() -> QFrame:
    """Вертикальная линия-разделитель толщиной 1 px."""
    line = QFrame()
    line.setObjectName("v_line")
    line.setFixedWidth(1)
    line.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
    line.setStyleSheet(f"background-color: {LINE};")
    return line


def stub(side: int, radius: int = 8) -> QFrame:
    """Квадратная заглушка («обложка») с тонкой скруглённой рамкой."""
    box = QFrame()
    box.setFixedSize(side, side)
    box.setStyleSheet(
        f"QFrame {{ border: 1px solid {STUB}; border-radius: {radius}px; background: #ffffff; }}"
    )
    return box


def nav_button(text: str) -> QPushButton:
    """Пункт навигации: плоская кнопка, текст слева, без рамки."""
    button = QPushButton(text)
    button.setFlat(True)
    button.setStyleSheet(
        "QPushButton { text-align: left; border: none; padding: 6px 12px; background: transparent; }"
    )
    return button


def control_button(text: str, size: int = 32, round_shape: bool = False) -> QToolButton:
    """Кнопка управления плеером; round_shape=True — круглая кнопка «играть»."""
    button = QToolButton()
    button.setText(text)
    button.setFixedSize(size, size)
    if round_shape:
        button.setStyleSheet(
            f"QToolButton {{ border: 1px solid #616161; border-radius: {size // 2}px; background: #ffffff; }}"
        )
    else:
        button.setStyleSheet("QToolButton { border: none; background: transparent; }")
    return button


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Плеер — раскладка")
        self.resize(1200, 680)  # то же соотношение сторон, что у макета

        # Корневой layout: [верхняя зона] [линия] [панель плеера] [полоса]
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)  # промежутки создают внутренние отступы панелей

        root.addLayout(self._top_zone(), 1)  # растягивается на всё оставшееся место
        root.addWidget(h_line())
        root.addWidget(self._player_panel())

    def _top_zone(self) -> QHBoxLayout:
        """Верхняя зона: три колонки ≈ 20 / 55 / 25 %, между ними линии."""
        zone = QHBoxLayout()
        zone.setSpacing(0)
        zone.addWidget(self._nav_panel(), 20)
        zone.addWidget(v_line())
        zone.addWidget(self._search_panel(), 55)
        zone.addWidget(v_line())
        zone.addWidget(self._cover_panel(), 25)
        return zone

    def _nav_panel(self) -> QWidget:
        """Левая колонка: два блока навигации, разделённые линией (она на ≈1/3 высоты).

        Отступ слева/справа — не у компоновщика, а у самих кнопок, чтобы линия
        шла от края окна до вертикального разделителя, как на макете.
        """
        panel = QWidget()
        panel.setObjectName("nav")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, MARGIN, 0, MARGIN)
        layout.setSpacing(0)

        layout.addWidget(nav_button("Главная"), 1, Qt.AlignmentFlag.AlignTop)
        layout.addWidget(h_line())
        layout.addWidget(nav_button("Плейлисты"), 2, Qt.AlignmentFlag.AlignTop)
        return panel

    def _search_panel(self) -> QWidget:
        """Центральная колонка: поле поиска и прокручиваемый столбец обложек."""
        panel = QWidget()
        panel.setObjectName("search")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(MARGIN, MARGIN, MARGIN, 0)
        layout.setSpacing(MARGIN)

        search = QLineEdit()
        search.setPlaceholderText("ПОИСК")
        search.setClearButtonEnabled(True)
        search.setFixedHeight(32)
        search.setStyleSheet(
            f"QLineEdit {{ border: 1px solid {STUB}; border-radius: 16px; padding: 0 14px; background: #ffffff; }}"
        )
        layout.addWidget(search)

        results = QWidget()
        results_layout = QVBoxLayout(results)
        results_layout.setContentsMargins(0, 0, 0, 0)
        results_layout.setSpacing(MARGIN)
        for _ in range(30):
            results_layout.addWidget(stub(48), 0, Qt.AlignmentFlag.AlignLeft)
        results_layout.addStretch()

        scroll = QScrollArea()  # если обложек много — столбец прокручивается
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(results)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 8px;
                margin: 0;
            }
            QScrollBar::handle:vertical {
                background: #bdbdbd;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)
        layout.addWidget(scroll, 1)
        return panel

    def _cover_panel(self) -> QWidget:
        """Правая колонка: большая обложка текущего трека слева вверху, ниже — свободное место."""
        panel = QWidget()
        panel.setObjectName("cover")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(MARGIN, MARGIN, MARGIN, MARGIN)
        layout.addWidget(stub(140, 12), 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        layout.addStretch()
        return panel

    def _player_panel(self) -> QWidget:
        """Нижняя панель: слева трек, в центре управление и прогресс, справа громкость."""
        panel = QWidget()
        panel.setObjectName("player")
        panel.setFixedHeight(100)  # ≈ 15 % высоты окна; остальное — верхней зоне

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(MARGIN, 8, MARGIN, 8)
        layout.setSpacing(16)

        # Слева: мини-обложка и две строки подписи
        track = QHBoxLayout()
        track.setSpacing(MARGIN)
        track.addWidget(stub(44, 6))
        track_text = QVBoxLayout()
        track_text = QVBoxLayout()
        info = QLabel("<b>Название трека</b><br>Автор")
        info.setStyleSheet("margin: 0; padding: 0; line-height: 1.0;")
        track_text.addWidget(info)
        track.addLayout(track_text)
        track.addStretch()
        layout.addLayout(track, 30)

        # В центре: кнопки ◀ (▶) ▶, под ними прогресс и метки времени под его концами
        center = QVBoxLayout()
        center.setSpacing(0)
        controls = QHBoxLayout()
        controls.setSpacing(14)
        controls.addStretch()
        controls.addWidget(control_button("◀"))
        controls.addWidget(control_button("▶", 36, round_shape=True))
        controls.addWidget(control_button("▶"))
        controls.addStretch()
        center.addLayout(controls)

        progress = QSlider(Qt.Orientation.Horizontal)
        progress.setRange(0, 100)
        center.addWidget(progress)
        times = QHBoxLayout()
        times.addWidget(QLabel("0:00"))
        times.addStretch()
        times.addWidget(QLabel("0:00"))
        center.addLayout(times)
        layout.addLayout(center, 40)

        # Справа: громкость
        volume = QHBoxLayout()
        volume.setSpacing(8)
        volume.addStretch()
        volume.addWidget(QLabel("Громкость"))
        volume_slider = QSlider(Qt.Orientation.Horizontal)
        volume_slider.setRange(0, 100)
        volume_slider.setValue(60)
        volume_slider.setFixedWidth(140)  # короткий ползунок, как на макете
        volume.addWidget(volume_slider)
        layout.addLayout(volume, 30)
        return panel


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # одинаковый вид на разных платформах
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())

from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTabWidget, QFormLayout, QGridLayout, QToolButton,
    QSizePolicy
)


STYLE = """
QWidget {
    background: #171e27;
    color: #e5eaf0;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QTabWidget::pane {
    border: 1px solid #344252;
    background: #1c2632;
    top: -1px;
}
QTabBar {
    background: #171e27;
}
QTabBar::tab {
    background: #202b38;
    color: #aebbc9;
    border: 1px solid #344252;
    padding: 9px 18px;
    margin-right: 3px;
    min-width: 76px;
}
QTabBar::tab:selected {
    background: #2a3949;
    color: #ffffff;
    border-bottom: 2px solid #67a9cf;
}
QPushButton {
    background: #2a3949;
    color: #e9f0f6;
    border: 1px solid #405367;
    padding: 7px 12px;
    min-height: 18px;
}
QPushButton:hover { background: #35495d; }
QPushButton:pressed { background: #202c39; }
QPushButton:disabled {
    color: #778594;
    background: #202a35;
    border-color: #303d4b;
}
QToolButton {
    background: #202b38;
    color: #dce5ed;
    border: 1px solid #344252;
    padding: 9px;
    text-align: center;
}
QToolButton:hover { background: #29394a; border-color: #52718b; }
QToolButton:checked {
    background: #2a4053;
    border: 1px solid #6ba6c8;
    color: #ffffff;
}
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 14px; height: 14px; }
QLabel#muted { color: #aab7c4; }
QLabel#sectionTitle { font-size: 12pt; font-weight: 600; color: #f2f5f8; }
QLabel#appTitle { font-size: 15pt; font-weight: 600; color: #f4f7fa; }
QLabel#petName { font-size: 15pt; font-weight: 600; color: #f4f7fa; }
QFrame#panel {
    background: #202b38;
    border: 1px solid #344252;
}
QFrame#preview {
    background: #141b23;
    border: 1px solid #344252;
}
"""


class PetManager(QWidget):
    """Library-style control window for the running desktop pets."""

    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.setWindowTitle("Desktop Pets")
        self.setMinimumSize(760, 500)
        self.resize(900, 570)
        self.setStyleSheet(STYLE)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(18)

        brand = QVBoxLayout()
        brand.setSpacing(0)
        app_title = QLabel("Desktop Pets")
        app_title.setObjectName("appTitle")
        app_subtitle = QLabel("COMPANION LIBRARY")
        app_subtitle.setObjectName("muted")
        app_subtitle.setStyleSheet("font-size:8pt; letter-spacing:1px;")
        brand.addWidget(app_title)
        brand.addWidget(app_subtitle)
        header.addLayout(brand)
        header.addStretch()

        self.header_status = QLabel()
        self.header_status.setObjectName("muted")
        header.addWidget(self.header_status, alignment=Qt.AlignmentFlag.AlignVCenter)
        root.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.addTab(self._library_page(), "Pets")
        self.tabs.addTab(self._settings_page(), "Settings")
        root.addWidget(self.tabs, 1)

        footer = QHBoxLayout()
        footer_label = QLabel("Pets continue running when this window is closed.")
        footer_label.setObjectName("muted")
        footer.addWidget(footer_label)
        footer.addStretch()
        close_button = QPushButton("Minimize to tray")
        close_button.clicked.connect(self.hide)
        footer.addWidget(close_button)
        root.addLayout(footer)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh)
        self.refresh_timer.start(500)
        self.refresh()

    def _library_page(self):
        page = QWidget()
        outer = QHBoxLayout(page)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(12)

        # Left: installed pet library.
        library = QWidget()
        library.setMinimumWidth(330)
        library.setMaximumWidth(430)
        left = QVBoxLayout(library)
        left.setContentsMargins(0, 0, 0, 0)
        left.setSpacing(10)

        library_header = QHBoxLayout()
        heading = QLabel("Installed")
        heading.setObjectName("sectionTitle")
        self.pet_count = QLabel("1 pet")
        self.pet_count.setObjectName("muted")
        library_header.addWidget(heading)
        library_header.addStretch()
        library_header.addWidget(self.pet_count)
        left.addLayout(library_header)

        grid_panel = QFrame()
        grid_panel.setObjectName("panel")
        grid = QGridLayout(grid_panel)
        grid.setContentsMargins(10, 10, 10, 10)
        grid.setSpacing(8)

        source_pixmap = self.pet.frames[0]
        tile_pixmap = source_pixmap.scaled(
            92, 92, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        )
        self.pet_tile = QToolButton()
        self.pet_tile.setCheckable(True)
        self.pet_tile.setChecked(True)
        self.pet_tile.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.pet_tile.setIcon(QIcon(tile_pixmap))
        self.pet_tile.setIconSize(QSize(92, 92))
        self.pet_tile.setText("Orange Cat")
        self.pet_tile.setFixedSize(148, 148)
        self.pet_tile.setToolTip("Orange Cat — installed and running")
        grid.addWidget(self.pet_tile, 0, 0, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        self.add_tile = QToolButton()
        self.add_tile.setText("＋\nAdd pet")
        self.add_tile.setEnabled(False)
        self.add_tile.setFixedSize(148, 148)
        self.add_tile.setToolTip("Additional pet profiles are not supported yet.")
        grid.addWidget(self.add_tile, 0, 1, alignment=Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        left.addWidget(grid_panel, 1)

        library_note = QLabel("Pet profiles from your collection will appear here.")
        library_note.setObjectName("muted")
        library_note.setWordWrap(True)
        left.addWidget(library_note)

        # Right: selected pet details, preview and actions.
        details = QFrame()
        details.setObjectName("panel")
        details.setMinimumWidth(300)
        right = QVBoxLayout(details)
        right.setContentsMargins(14, 14, 14, 14)
        right.setSpacing(10)

        details_header = QHBoxLayout()
        details_title = QLabel("Pet details")
        details_title.setObjectName("sectionTitle")
        self.detail_state = QLabel()
        self.detail_state.setObjectName("muted")
        details_header.addWidget(details_title)
        details_header.addStretch()
        details_header.addWidget(self.detail_state)
        right.addLayout(details_header)

        preview_frame = QFrame()
        preview_frame.setObjectName("preview")
        preview_frame.setMinimumHeight(190)
        preview_frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        preview_layout = QVBoxLayout(preview_frame)
        preview_layout.setContentsMargins(8, 8, 8, 8)
        self.preview = QLabel()
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setPixmap(source_pixmap.scaled(
            192, 192, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        ))
        preview_layout.addWidget(self.preview)
        right.addWidget(preview_frame, 1)

        pet_name = QLabel("Orange Cat")
        pet_name.setObjectName("petName")
        right.addWidget(pet_name)

        self.pet_status = QLabel()
        self.pet_status.setObjectName("muted")
        right.addWidget(self.pet_status)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("color:#344252;")
        right.addWidget(separator)

        actions = QHBoxLayout()
        self.visibility_button = QPushButton()
        self.visibility_button.clicked.connect(self.toggle_visibility)
        self.pause_button = QPushButton()
        self.pause_button.clicked.connect(self.toggle_pause)
        actions.addWidget(self.visibility_button)
        actions.addWidget(self.pause_button)
        right.addLayout(actions)

        outer.addWidget(library, 3)
        outer.addWidget(details, 2)
        return page

    def _settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        heading = QLabel("General")
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)

        form = QFormLayout()
        form.setHorizontalSpacing(32)
        form.setVerticalSpacing(14)
        form.addRow("Pet window", QLabel("Always on top"))
        form.addRow("Display scale", QLabel("4× (128 × 128 pixels)"))
        layout.addLayout(form)

        note = QLabel(
            "More options will be added here as the pet system expands. "
            "For now, pet behavior and display settings remain in its profile."
        )
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()
        return page

    def toggle_visibility(self):
        if self.pet.isVisible():
            self.pet.hide()
        else:
            self.pet.show()
        self.refresh()

    def toggle_pause(self):
        self.pet.toggle_pause()
        self.refresh()

    def refresh(self):
        visible = self.pet.isVisible()
        paused = self.pet.paused

        if not visible:
            status = "Hidden"
        elif paused:
            status = "Paused"
        else:
            status = self.pet.state.capitalize()

        self.header_status.setText("Application paused" if paused else "Application running")
        self.detail_state.setText("Hidden" if not visible else ("Paused" if paused else "Active"))
        self.pet_status.setText(f"Current state: {status}")
        self.visibility_button.setText("Show pet" if not visible else "Hide pet")
        self.pause_button.setText("Resume" if paused else "Pause")

    def closeEvent(self, event):
        event.ignore()
        self.hide()

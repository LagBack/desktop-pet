from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTabWidget, QCheckBox, QFormLayout, QSizePolicy
)


STYLE = """
QWidget {
    background: #202124;
    color: #e6e6e6;
    font-family: "Segoe UI";
    font-size: 10pt;
}
QTabWidget::pane {
    border: 1px solid #3b3d40;
    background: #252629;
    top: -1px;
}
QTabBar::tab {
    background: #202124;
    color: #aeb0b4;
    border: 1px solid #3b3d40;
    padding: 8px 16px;
    margin-right: 2px;
}
QTabBar::tab:selected {
    background: #2b2d30;
    color: #ffffff;
    border-bottom: 2px solid #d58a45;
}
QPushButton {
    background: #34363a;
    color: #eeeeee;
    border: 1px solid #4a4c50;
    padding: 7px 12px;
    min-height: 18px;
}
QPushButton:hover { background: #414348; }
QPushButton:pressed { background: #292a2d; }
QPushButton:disabled { color: #77797d; background: #292a2d; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 14px; height: 14px; }
QLabel#muted { color: #a1a3a7; }
QLabel#sectionTitle { font-size: 12pt; font-weight: 600; }
QFrame#panel {
    background: #292b2f;
    border: 1px solid #3b3d40;
}
"""


class PetManager(QWidget):
    """Compact control window for the running desktop pets."""

    def __init__(self, pet):
        super().__init__()
        self.pet = pet
        self.setWindowTitle("Desktop Pets")
        self.setMinimumSize(620, 420)
        self.resize(700, 470)
        self.setStyleSheet(STYLE)

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(14)

        header = QHBoxLayout()
        title_group = QVBoxLayout()
        title = QLabel("Desktop Pets")
        title.setObjectName("sectionTitle")
        subtitle = QLabel("Manage your desktop companions")
        subtitle.setObjectName("muted")
        title_group.addWidget(title)
        title_group.addWidget(subtitle)
        header.addLayout(title_group)
        header.addStretch()
        self.header_status = QLabel()
        self.header_status.setObjectName("muted")
        header.addWidget(self.header_status, alignment=Qt.AlignmentFlag.AlignVCenter)
        root.addLayout(header)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._pets_page(), "Pets")
        self.tabs.addTab(self._settings_page(), "Settings")
        self.tabs.addTab(self._about_page(), "About")

        footer = QHBoxLayout()
        footer.addWidget(QLabel("Desktop Pets  •  Early development"))
        footer.addStretch()
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.hide)
        footer.addWidget(close_button)
        root.addLayout(footer)

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh)
        self.refresh_timer.start(500)
        self.refresh()

    def _pets_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        heading = QLabel("Your pets")
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)

        panel = QFrame()
        panel.setObjectName("panel")
        row = QHBoxLayout(panel)
        row.setContentsMargins(14, 14, 14, 14)
        row.setSpacing(16)

        preview = QLabel()
        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        preview.setFixedSize(76, 76)
        preview.setStyleSheet("background:#202124; border:1px solid #414348;")
        preview.setPixmap(self.pet.frames[0].scaled(
            64, 64, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.FastTransformation
        ))
        row.addWidget(preview)

        details = QVBoxLayout()
        name = QLabel("Orange Cat")
        name.setObjectName("sectionTitle")
        self.pet_status = QLabel()
        self.pet_status.setObjectName("muted")
        details.addWidget(name)
        details.addWidget(self.pet_status)
        details.addStretch()
        row.addLayout(details, 1)

        controls = QVBoxLayout()
        self.visibility_button = QPushButton()
        self.visibility_button.clicked.connect(self.toggle_visibility)
        self.pause_button = QPushButton()
        self.pause_button.clicked.connect(self.toggle_pause)
        controls.addWidget(self.visibility_button)
        controls.addWidget(self.pause_button)
        row.addLayout(controls)
        layout.addWidget(panel)

        add_row = QHBoxLayout()
        add_label = QLabel("More companions")
        add_label.setObjectName("sectionTitle")
        add_row.addWidget(add_label)
        add_row.addStretch()
        add_button = QPushButton("Add pet")
        add_button.setEnabled(False)
        add_button.setToolTip("Support for additional pets is coming later.")
        add_row.addWidget(add_button)
        layout.addLayout(add_row)

        note = QLabel("Additional pets will appear here when their profiles are added to the pets folder.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()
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
        form.setHorizontalSpacing(28)
        form.setVerticalSpacing(14)
        always_on_top = QLabel("Enabled")
        always_on_top.setObjectName("muted")
        form.addRow("Pet window", always_on_top)
        scale = QLabel("4× (128 × 128 pixels)")
        scale.setObjectName("muted")
        form.addRow("Display scale", scale)
        layout.addLayout(form)

        note = QLabel("More settings will become available as the manager and pet system expand.")
        note.setObjectName("muted")
        note.setWordWrap(True)
        layout.addWidget(note)
        layout.addStretch()
        return page

    def _about_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        heading = QLabel("A small companion for your desktop.")
        heading.setObjectName("sectionTitle")
        description = QLabel(
            "Desktop Pets is a lightweight desktop companion app. "
            "Pets run independently of this manager window."
        )
        description.setObjectName("muted")
        description.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(description)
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
        self.header_status.setText("Running" if not paused else "Paused")
        if not visible:
            status = "Hidden"
        elif paused:
            status = "Paused"
        else:
            status = self.pet.state.capitalize()
        self.pet_status.setText(f"Status: {status}")
        self.visibility_button.setText("Hide pet" if visible else "Show pet")
        self.pause_button.setText("Resume" if paused else "Pause")

    def closeEvent(self, event):
        event.ignore()
        self.hide()

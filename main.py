import json
import math
import random
import sys
import time
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtGui import QAction, QImage, QPixmap, QTransform, QIcon
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QWidget, QSystemTrayIcon, QStyle

ROOT = Path(__file__).resolve().parent
PET_DIR = ROOT / "pets" / "cat"
CONFIG = json.loads((PET_DIR / "pet.json").read_text(encoding="utf-8"))
SHEET_PATH = PET_DIR / "assets" / "sheet.png"
SAVE_PATH = ROOT / "data" / "settings.json"


class DesktopPet(QWidget):
    """A small autonomous desktop pet driven by a simple behavior state machine."""

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)

        self.scale = int(CONFIG.get("scale", 4))
        self.frame_w = int(CONFIG["frame_width"])
        self.frame_h = int(CONFIG["frame_height"])
        self.display_w = self.frame_w * self.scale
        self.display_h = self.frame_h * self.scale
        self.setFixedSize(self.display_w, self.display_h)

        self.label = QLabel(self)
        self.label.setGeometry(0, 0, self.display_w, self.display_h)
        self.label.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.sheet = QImage(str(SHEET_PATH))
        if self.sheet.isNull():
            raise RuntimeError(f"Could not load sprite sheet: {SHEET_PATH}")

        self.animations = CONFIG["animations"]
        self.behavior = CONFIG.get("behavior", {})
        self.frames = {}
        self._load_frames()

        self.current_animation = None
        self.frame_index = 0
        self.direction = 1
        self.state = "idle"
        self.paused = False
        self.paused_at = None
        self.paused_behavior_remaining = None
        self.dragging = False
        self.drag_offset = QPoint()

        # Movement is measured in pixels per second, not pixels per timer tick.
        self.target_x = float(self.x())
        self.position_x = float(self.x())
        self.move_speed = 0.0
        self.last_tick = time.monotonic()
        self.hop_started = None
        self.hop_pending = False
        self.hop_duration = 0.55
        self.base_y = 0

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.advance_animation)

        self.move_timer = QTimer(self)
        self.move_timer.timeout.connect(self.update_simulation)
        self.move_timer.start(16)

        self.behavior_timer = QTimer(self)
        self.behavior_timer.setSingleShot(True)
        self.behavior_timer.timeout.connect(self.choose_next_behavior)

        self.load_position()
        self.base_y = self.y()
        self.position_x = float(self.x())
        self.target_x = self.position_x
        self.show()
        self.set_animation("idle")
        self.schedule_next_behavior(random.randint(1500, 3500))

    def _load_frames(self):
        for animation in self.animations.values():
            for frame_number in animation["frames"]:
                if frame_number in self.frames:
                    continue
                col = frame_number % 4
                row = frame_number // 4
                frame = self.sheet.copy(
                    col * self.frame_w, row * self.frame_h,
                    self.frame_w, self.frame_h
                )
                scaled = frame.scaled(
                    self.display_w, self.display_h,
                    Qt.AspectRatioMode.IgnoreAspectRatio,
                    Qt.TransformationMode.FastTransformation
                )
                self.frames[frame_number] = QPixmap.fromImage(scaled)

    def set_animation(self, name):
        if name not in self.animations:
            name = "idle"
        if name == self.current_animation:
            self.show_frame()
            return
        self.current_animation = name
        self.frame_index = 0
        fps = max(1, int(self.animations[name].get("fps", 4)))
        if self.paused:
            self.animation_timer.stop()
        else:
            self.animation_timer.start(int(1000 / fps))
        self.show_frame()

    def show_frame(self):
        sequence = self.animations[self.current_animation]["frames"]
        frame_number = sequence[self.frame_index % len(sequence)]
        pixmap = self.frames[frame_number]
        if self.direction < 0:
            pixmap = pixmap.transformed(QTransform().scale(-1, 1))
        self.label.setPixmap(pixmap)

    def advance_animation(self):
        sequence = self.animations[self.current_animation]["frames"]
        if len(sequence) <= 1:
            return
        self.frame_index = (self.frame_index + 1) % len(sequence)
        self.show_frame()

    def range_setting(self, key, default):
        values = self.behavior.get(key, default)
        return float(values[0]), float(values[1])

    def schedule_next_behavior(self, milliseconds):
        if not self.paused and not self.dragging:
            self.behavior_timer.start(int(milliseconds))

    def choose_next_behavior(self):
        if self.paused or self.dragging:
            return

        roll = random.random()
        sleep_chance = float(self.behavior.get("sleep_chance", 0.10))
        sit_chance = float(self.behavior.get("sit_chance", 0.18))
        run_chance = float(self.behavior.get("run_chance", 0.22))

        if roll < sleep_chance:
            self.start_rest("sleep")
        elif roll < sleep_chance + sit_chance:
            self.start_rest("sit")
        else:
            self.start_travel("run" if random.random() < run_chance else "walk")

    def start_rest(self, rest_type):
        self.state = rest_type
        self.target_x = float(self.x())
        self.position_x = float(self.x())
        self.move_speed = 0.0
        self.hop_started = None
        self.set_animation(rest_type if rest_type in self.animations else "idle")

        key = "sleep_seconds" if rest_type == "sleep" else "sit_seconds"
        default = (12, 24) if rest_type == "sleep" else (5, 11)
        low, high = self.range_setting(key, default)
        self.schedule_next_behavior(random.uniform(low, high) * 1000)

    def start_travel(self, travel_type):
        screen = QApplication.screenAt(self.geometry().center()) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        margin = 8
        left = area.left() + margin
        right = max(left, area.right() - self.width() + 1 - margin)

        if travel_type == "run":
            distance_range = self.range_setting("run_distance", (120, 300))
            speed_range = self.range_setting("run_speed", (75, 115))
        else:
            distance_range = self.range_setting("walk_distance", (90, 260))
            speed_range = self.range_setting("walk_speed", (22, 38))

        distance = random.uniform(*distance_range)
        possible_directions = []
        if self.x() > left + 4:
            possible_directions.append(-1)
        if self.x() < right - 4:
            possible_directions.append(1)
        if not possible_directions:
            possible_directions = [-1, 1]

        # Usually continue in the same direction, but sometimes turn around.
        if self.direction in possible_directions and random.random() < 0.65:
            direction = self.direction
        else:
            direction = random.choice(possible_directions)

        self.direction = direction
        self.target_x = max(left, min(right, self.x() + direction * distance))
        if abs(self.target_x - self.x()) < 12:
            self.target_x = max(left, min(right, self.x() - direction * distance))

        self.move_speed = random.uniform(*speed_range)
        self.state = travel_type
        self.hop_started = None
        self.hop_pending = (random.random() < float(self.behavior.get("jump_chance_after_walk", 0.30)))
        self.set_animation("walk")

        travel_time = abs(self.target_x - self.x()) / max(1, self.move_speed)
        # The next decision happens after reaching the destination, with a little pause.
        self.behavior_timer.stop()
        self.schedule_next_behavior((travel_time + random.uniform(0.3, 1.0)) * 1000)

    def update_simulation(self):
        now = time.monotonic()
        dt = min(0.05, max(0.001, now - self.last_tick))
        self.last_tick = now

        if self.paused or self.dragging:
            return

        if self.state in ("walk", "run"):
            dx = self.target_x - self.position_x

            # Reaching the destination ends movement and the walk cycle together.
            if abs(dx) <= 0.75:
                self.position_x = float(self.target_x)
                self.move(round(self.position_x), self.base_y)
                self.move_speed = 0.0
                self.hop_started = None
                self.hop_pending = False
                self.state = "idle"
                self.set_animation("idle")
                return

            self.direction = 1 if dx > 0 else -1
            step = min(abs(dx), self.move_speed * dt)
            if step <= 0:
                self.move_speed = 0.0
                self.state = "idle"
                self.set_animation("idle")
                return

            # Accumulate fractional pixels instead of rounding every timer tick.
            # This prevents slow movement from appearing to pause between pixels.
            self.position_x += self.direction * step
            self.move(round(self.position_x), self.base_y)

            # The walk/run cycle is only active while the cat has a destination
            # and is physically progressing toward it.
            if self.current_animation != "walk":
                self.set_animation("walk")

            # A hop is a visual bounce while the horizontal movement continues.
            if self.hop_started is None and self.hop_pending:
                self.hop_started = now
                self.hop_pending = False
                self.hop_duration = random.uniform(0.38, 0.62)

            if self.hop_started is not None:
                elapsed = now - self.hop_started
                if elapsed >= self.hop_duration:
                    self.hop_started = None
                    self.move(round(self.position_x), self.base_y)
                else:
                    phase = elapsed / self.hop_duration
                    height = math.sin(math.pi * phase) * (9 * self.scale / 4)
                    self.move(round(self.position_x), self.base_y - int(height))
        else:
            # Resting states cannot retain a walk animation or a hop offset.
            self.move_speed = 0.0
            self.hop_started = None
            self.hop_pending = False
            self.position_x = float(self.x())
            self.move(self.x(), self.base_y)
            if self.current_animation == "walk":
                self.set_animation("idle")

    def load_position(self):
        SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        if SAVE_PATH.exists():
            try:
                data = json.loads(SAVE_PATH.read_text(encoding="utf-8"))
                self.move(int(data["x"]), int(data["y"]))
                self.position_x = float(data["x"])
                self.target_x = self.position_x
                return
            except Exception:
                pass
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 40, screen.bottom() - self.height() - 60)
        self.position_x = float(self.x())
        self.target_x = self.position_x

    def save_position(self):
        SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
        SAVE_PATH.write_text(
            json.dumps({"x": self.x(), "y": self.base_y}, indent=2),
            encoding="utf-8"
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.paused:
                event.ignore()
                return
            self.dragging = True
            self.behavior_timer.stop()
            self.hop_started = None
            self.move_speed = 0.0
            self.state = "held"
            self.set_animation("held")
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_context_menu(event.globalPosition().toPoint())
            event.accept()

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() & Qt.MouseButton.LeftButton:
            new_pos = event.globalPosition().toPoint() - self.drag_offset
            self.move(new_pos)
            self.position_x = float(new_pos.x())
            self.target_x = self.position_x
            self.base_y = new_pos.y()
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = False
            self.unsetCursor()
            self.state = "idle"
            self.set_animation("idle")
            self.position_x = float(self.x())
            self.target_x = self.position_x
            self.save_position()
            self.schedule_next_behavior(random.randint(2500, 6000))
            event.accept()

    def show_context_menu(self, position):
        menu = QMenu()
        pause_action = QAction("Resume" if self.paused else "Pause", self)
        pause_action.triggered.connect(self.toggle_pause)
        menu.addAction(pause_action)
        menu.addSeparator()
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.quit)
        menu.addAction(quit_action)
        menu.exec(position)

    def toggle_pause(self):
        self.paused = not self.paused
        if self.paused:
            # Freeze the current behavior, animation frame and any pending
            # behavior transition without changing the cat's state.
            self.paused_behavior_remaining = (
                self.behavior_timer.remainingTime()
                if self.behavior_timer.isActive() else None
            )
            self.behavior_timer.stop()
            self.animation_timer.stop()
            self.paused_at = time.monotonic()
        else:
            now = time.monotonic()
            self.last_tick = now
            if self.hop_started is not None and self.paused_at is not None:
                self.hop_started += now - self.paused_at
            self.paused_at = None

            # Resume the same animation from the exact frame where it paused.
            fps = max(1, int(self.animations[self.current_animation].get("fps", 4)))
            self.animation_timer.start(int(1000 / fps))

            # Continue the pending behavior timer rather than choosing a new
            # behavior immediately after resuming.
            if self.paused_behavior_remaining is not None:
                self.behavior_timer.start(max(0, self.paused_behavior_remaining))
            self.paused_behavior_remaining = None

    def closeEvent(self, event):
        self.save_position()
        event.accept()


if __name__ == "__main__":
    from manager import PetManager

    app = QApplication(sys.argv)
    app.setApplicationName("Desktop Pets")
    app_icon = QIcon(str(Path(__file__).resolve().parent / "favicon.ico"))
    app.setWindowIcon(app_icon)
    app.setQuitOnLastWindowClosed(False)

    # A second launch asks the existing process to open its manager instead
    # of creating another pet or another tray icon.
    server_name = "DesktopPets_LagBack_DesktopPet"
    server = QLocalServer()

    if not server.listen(server_name):
        socket = QLocalSocket()
        socket.connectToServer(server_name)
        if socket.waitForConnected(500):
            socket.write(b"open")
            socket.waitForBytesWritten(500)
            socket.disconnectFromServer()
            sys.exit(0)

        # The server name can remain after an unexpected process exit.
        QLocalServer.removeServer(server_name)
        if not server.listen(server_name):
            sys.exit(1)

    pet = DesktopPet()
    manager = PetManager(pet)

    def handle_activation_request():
        while server.hasPendingConnections():
            connection = server.nextPendingConnection()
            if connection.waitForReadyRead(500):
                if bytes(connection.readAll()).strip() == b"open":
                    manager.show()
                    manager.raise_()
                    manager.activateWindow()
            connection.disconnectFromServer()
            connection.deleteLater()

    server.newConnection.connect(handle_activation_request)

    tray = QSystemTrayIcon(app_icon, app)
    tray.setToolTip("Desktop Pets")

    tray_menu = QMenu()
    open_manager_action = QAction("Open Desktop Pets", tray_menu)
    open_manager_action.triggered.connect(manager.show)
    tray_menu.addAction(open_manager_action)

    tray_menu.addSeparator()
    remove_pet_action = QAction("Remove pet", tray_menu)
    remove_pet_action.triggered.connect(manager.remove_pet)
    tray_menu.addAction(remove_pet_action)

    pause_action = QAction("Pause", tray_menu)
    pause_action.triggered.connect(manager.toggle_pause)
    tray_menu.addAction(pause_action)

    def update_tray_actions():
        removed = manager.pet_removed
        remove_pet_action.setEnabled(not removed)
        pause_action.setEnabled(not removed)
        pause_action.setText("Resume" if not removed and pet.paused else "Pause")

    tray_menu.addSeparator()
    quit_action = QAction("Quit Desktop Pets", tray_menu)
    quit_action.triggered.connect(app.quit)
    tray_menu.addAction(quit_action)

    tray_menu.aboutToShow.connect(update_tray_actions)
    tray.setContextMenu(tray_menu)
    tray.activated.connect(
        lambda reason: manager.show()
        if reason == QSystemTrayIcon.ActivationReason.Trigger else None
    )
    tray.show()

    manager.show()
    sys.exit(app.exec())

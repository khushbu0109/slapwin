from __future__ import annotations

import shutil
import webbrowser
from pathlib import Path

from PyQt5.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from desktop_app.config import DesktopSettings
from desktop_app.ui.styles import APP_STYLESHEET
from desktop_app.utils.api_client import ApiClient, ApiError
from desktop_app.utils.app_state import AppStateStore
from desktop_app.utils.audio_detector import AudioDetector
from desktop_app.utils.audio_player import AudioPlayer
from desktop_app.utils.sound_library import get_available_sounds, resolve_sound_path
from desktop_app.utils.system_tray import SlapWinTray


class AuthDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Create or Login to SlapWin")
        self.resize(420, 240)
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)

        layout = QVBoxLayout(self)
        form = QFormLayout()
        form.addRow("Email", self.email_input)
        form.addRow("Phone", self.phone_input)
        form.addRow("Password", self.password_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        self.signup_button = QPushButton("Create Account")
        self.login_button = QPushButton("Login")
        buttons.addWidget(self.signup_button)
        buttons.addWidget(self.login_button)
        layout.addLayout(buttons)


class MainWindow(QMainWindow):
    def __init__(self, settings: DesktopSettings) -> None:
        super().__init__()
        self._allow_close = False
        self.settings = settings
        self.state_store = AppStateStore(settings)
        self.api_client = ApiClient(settings, token=self.state_store.get("token", ""))
        self.audio_player = AudioPlayer()
        self.detector = AudioDetector()
        self.detector.set_threshold(float(self.state_store.get("sensitivity", settings.default_threshold)))
        self.detector.detection.connect(self.handle_detection)
        self.detector.error.connect(self.show_status_error)
        self.detector.listening_changed.connect(self.on_listening_changed)

        self.setWindowTitle("SlapWin")
        self.setMinimumSize(660, 520)
        self.setStyleSheet(APP_STYLESHEET)

        self.icon = self._load_icon()
        self.setWindowIcon(self.icon)
        self.tray = SlapWinTray(self.icon, self)
        self.tray.show_action.triggered.connect(self.show_normal)
        self.tray.toggle_action.triggered.connect(self.toggle_listening)
        self.tray.quit_action.triggered.connect(self.exit_app)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

        self._build_ui()
        self._load_initial_state()
        self.refresh_user_profile()
        self._animate_toggle()
        self._track_install_once()
        if self.state_store.get("auto_start_listening", settings.auto_start_listening):
            QTimer.singleShot(250, self.start_listening)

    def _load_icon(self) -> QIcon:
        png_icon = self.settings.assets_dir / "slapwin_icon.png"
        if png_icon.exists():
            return QIcon(str(png_icon))
        return self.style().standardIcon(self.style().SP_MediaVolume)

    def _build_ui(self) -> None:
        container = QWidget()
        root = QVBoxLayout(container)
        root.setContentsMargins(22, 22, 22, 22)
        root.setSpacing(18)

        header_card = QFrame()
        header_card.setObjectName("Card")
        header_layout = QVBoxLayout(header_card)
        title = QLabel("SlapWin")
        title.setStyleSheet("font-size: 30px; font-weight: 700; color: #B85400;")
        subtitle = QLabel("Turn claps and laptop taps into instant fun sound effects.")
        subtitle.setWordWrap(True)
        self.status_badge = QLabel("Listening")
        self.status_badge.setObjectName("StatusBadge")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_layout.addWidget(self.status_badge, alignment=Qt.AlignLeft)
        root.addWidget(header_card)

        control_card = QFrame()
        control_card.setObjectName("Card")
        control_layout = QVBoxLayout(control_card)
        self.toggle_button = QPushButton("Turn Listening Off")
        self.toggle_button.setObjectName("ToggleButton")
        self.toggle_button.clicked.connect(self.toggle_listening)
        control_layout.addWidget(self.toggle_button)

        sound_row = QHBoxLayout()
        sound_row.addWidget(QLabel("Sound effect"))
        self.sound_combo = QComboBox()
        self.sound_combo.currentIndexChanged.connect(self.on_sound_changed)
        sound_row.addWidget(self.sound_combo, stretch=1)
        control_layout.addLayout(sound_row)

        sensitivity_row = QHBoxLayout()
        self.sensitivity_label = QLabel("Sensitivity: 30%")
        self.sensitivity_slider = QSlider(Qt.Horizontal)
        self.sensitivity_slider.setMinimum(5)
        self.sensitivity_slider.setMaximum(95)
        self.sensitivity_slider.valueChanged.connect(self.on_sensitivity_changed)
        sensitivity_row.addWidget(self.sensitivity_label)
        sensitivity_row.addWidget(self.sensitivity_slider, stretch=1)
        control_layout.addLayout(sensitivity_row)

        volume_row = QHBoxLayout()
        self.volume_label = QLabel("Volume: 80%")
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setMinimum(0)
        self.volume_slider.setMaximum(100)
        self.volume_slider.valueChanged.connect(self.on_volume_changed)
        volume_row.addWidget(self.volume_label)
        volume_row.addWidget(self.volume_slider, stretch=1)
        control_layout.addLayout(volume_row)
        root.addWidget(control_card)

        bottom_card = QFrame()
        bottom_card.setObjectName("Card")
        bottom_layout = QVBoxLayout(bottom_card)
        self.plan_label = QLabel()
        self.usage_label = QLabel()
        self.last_event_label = QLabel("Last trigger strength: waiting...")
        self.upgrade_button = QPushButton("Upgrade to Premium - Rs. 350")
        self.upgrade_button.setObjectName("UpgradeButton")
        self.upgrade_button.clicked.connect(self.start_upgrade_flow)
        self.upload_button = QPushButton("Upload Custom Sound")
        self.upload_button.clicked.connect(self.upload_custom_sound)
        bottom_layout.addWidget(self.plan_label)
        bottom_layout.addWidget(self.usage_label)
        bottom_layout.addWidget(self.last_event_label)
        bottom_layout.addWidget(self.upgrade_button)
        bottom_layout.addWidget(self.upload_button)
        root.addWidget(bottom_card)

        helper = QLabel(
            "Tip: close the window and SlapWin stays in the system tray so detection keeps running in the background."
        )
        helper.setWordWrap(True)
        root.addWidget(helper)

        self.setCentralWidget(container)

    def _load_initial_state(self) -> None:
        enabled = bool(self.state_store.get("enabled", True))
        self.sensitivity_slider.setValue(int(float(self.state_store.get("sensitivity", 0.30)) * 100))
        self.volume_slider.setValue(int(float(self.state_store.get("volume", 0.80)) * 100))
        self._refresh_sound_list()
        self._sync_status_labels(enabled)
        self.update_plan_labels()
        self.upload_button.setEnabled(bool(self.state_store.get("is_premium", False)))

    def _animate_toggle(self) -> None:
        self.animation = QPropertyAnimation(self.toggle_button, b"minimumWidth", self)
        self.animation.setDuration(550)
        self.animation.setStartValue(250)
        self.animation.setEndValue(420)
        self.animation.setEasingCurve(QEasingCurve.OutBack)
        self.animation.start()

    def _refresh_sound_list(self) -> None:
        current_sound = self.state_store.get("selected_sound", "free/clap_pop.wav")
        self.sound_combo.blockSignals(True)
        self.sound_combo.clear()
        options = get_available_sounds(self.settings, bool(self.state_store.get("is_premium", False)))
        for option in options:
            label = option.label if not option.premium_only else f"{option.label} (Premium)"
            if option.is_custom:
                label = f"{option.label} (Custom)"
            self.sound_combo.addItem(label, option.id)
        index = self.sound_combo.findData(current_sound)
        self.sound_combo.setCurrentIndex(max(index, 0))
        self.sound_combo.blockSignals(False)

    def _sync_status_labels(self, enabled: bool) -> None:
        self.state_store.set("enabled", enabled)
        if enabled:
            self.status_badge.setText("Listening")
            self.toggle_button.setText("Turn Listening Off")
            self.tray.toggle_action.setText("Pause Listening")
        else:
            self.status_badge.setText("Off")
            self.toggle_button.setText("Turn Listening On")
            self.tray.toggle_action.setText("Resume Listening")

    def _track_install_once(self) -> None:
        if self.state_store.get("install_tracked", False):
            return
        install_log = self.settings.user_data_dir / "analytics.log"
        with install_log.open("a", encoding="utf-8") as handle:
            handle.write("install_event=desktop_app_started\n")
        self.state_store.set("install_tracked", True)

    def start_listening(self) -> None:
        self.detector.start()

    def stop_listening(self) -> None:
        self.detector.stop()

    def toggle_listening(self) -> None:
        if self.state_store.get("enabled", True):
            self.stop_listening()
        else:
            self.start_listening()

    def on_listening_changed(self, enabled: bool) -> None:
        self._sync_status_labels(enabled)

    def on_sound_changed(self) -> None:
        sound_id = self.sound_combo.currentData()
        if sound_id:
            self.state_store.set("selected_sound", sound_id)

    def on_sensitivity_changed(self, value: int) -> None:
        threshold = value / 100.0
        self.detector.set_threshold(threshold)
        self.state_store.set("sensitivity", threshold)
        self.sensitivity_label.setText(f"Sensitivity: {value}%")

    def on_volume_changed(self, value: int) -> None:
        volume = value / 100.0
        self.state_store.set("volume", volume)
        self.volume_label.setText(f"Volume: {value}%")

    def update_plan_labels(self) -> None:
        is_premium = bool(self.state_store.get("is_premium", False))
        usage_count = int(self.state_store.get("usage_count", 0))
        if is_premium:
            self.plan_label.setText("Plan: Premium unlocked. You have access to premium and custom sounds.")
            self.usage_label.setText(f"Triggers used: {usage_count} (unlimited)")
        else:
            remaining = max(0, self.settings.free_usage_limit - usage_count)
            self.plan_label.setText("Plan: Free. Includes 5 sounds and limited usage.")
            self.usage_label.setText(f"Free triggers remaining: {remaining} / {self.settings.free_usage_limit}")

    def handle_detection(self, rms_value: float) -> None:
        if not self.state_store.get("enabled", True):
            return
        is_premium = bool(self.state_store.get("is_premium", False))
        usage_count = int(self.state_store.get("usage_count", 0))
        if not is_premium and usage_count >= self.settings.free_usage_limit:
            self.status_badge.setText("Free limit reached")
            self.last_event_label.setText("Upgrade to continue using more triggers.")
            return
        sound_id = self.state_store.get("selected_sound", "free/clap_pop.wav")
        sound_path = resolve_sound_path(self.settings, sound_id)
        if not sound_path or not sound_path.exists():
            self.show_status_error("Selected sound file is missing.")
            return
        try:
            self.audio_player.play(sound_path, float(self.state_store.get("volume", self.settings.default_volume)))
        except Exception as exc:
            self.show_status_error(f"Playback error: {exc}")
            return
        self.state_store.update(
            {
                "usage_count": usage_count + 1,
                "trigger_count": int(self.state_store.get("trigger_count", 0)) + 1,
            }
        )
        analytics_log = self.settings.user_data_dir / "analytics.log"
        with analytics_log.open("a", encoding="utf-8") as handle:
            handle.write(f"sound_trigger={rms_value:.4f}\n")
        self.last_event_label.setText(f"Last trigger strength: {rms_value:.3f}")
        self.update_plan_labels()

    def show_status_error(self, message: str) -> None:
        self.status_badge.setText("Error")
        self.last_event_label.setText(message)

    def start_upgrade_flow(self) -> None:
        dialog = AuthDialog(self)
        dialog.signup_button.clicked.connect(lambda: self._handle_auth(dialog, mode="signup"))
        dialog.login_button.clicked.connect(lambda: self._handle_auth(dialog, mode="login"))
        dialog.exec_()

    def _handle_auth(self, dialog: AuthDialog, mode: str) -> None:
        email = dialog.email_input.text().strip()
        phone = dialog.phone_input.text().strip()
        password = dialog.password_input.text().strip()
        if not email or not phone or not password:
            QMessageBox.warning(self, "Missing Information", "Please enter email, phone, and password.")
            return
        try:
            if mode == "signup":
                response = self.api_client.signup(email, phone, password)
            else:
                response = self.api_client.login(email, password)
            token = response["access_token"]
            user = response["user"]
            self.api_client.set_token(token)
            self.state_store.update(
                {
                    "token": token,
                    "user_email": user["email"],
                    "user_phone": user["phone"],
                    "is_premium": bool(user.get("is_premium", False)),
                }
            )
            dialog.accept()
            if user.get("is_premium"):
                self.finish_premium_unlock()
                QMessageBox.information(self, "Already Premium", "This account already has premium unlocked.")
                return
            order = self.api_client.create_order(user["email"], user["phone"])
            separator = "&" if "?" in order["checkout_url"] else "?"
            webbrowser.open(f"{order['checkout_url']}{separator}checkout_token={order['checkout_token']}")
            QMessageBox.information(
                self,
                "Payment Started",
                "The payment page has opened in your browser. After payment finishes, click OK and SlapWin will refresh premium status.",
            )
            self.refresh_user_profile()
        except ApiError as exc:
            QMessageBox.warning(self, "Server Error", str(exc))
        except Exception as exc:
            QMessageBox.warning(self, "Unexpected Error", str(exc))

    def refresh_user_profile(self) -> None:
        token = self.state_store.get("token", "")
        if not token:
            return
        self.api_client.set_token(token)
        try:
            user = self.api_client.verify_user()
            self.state_store.update(
                {
                    "user_email": user["email"],
                    "user_phone": user["phone"],
                    "is_premium": bool(user.get("is_premium", False)),
                    "premium_unlocked_at": user.get("premium_expires_at") or "lifetime",
                }
            )
            if bool(user.get("is_premium", False)):
                self.finish_premium_unlock()
        except ApiError:
            pass

    def finish_premium_unlock(self) -> None:
        self.state_store.set("is_premium", True)
        self._refresh_sound_list()
        self.upload_button.setEnabled(True)
        self.update_plan_labels()
        analytics_log = self.settings.user_data_dir / "analytics.log"
        with analytics_log.open("a", encoding="utf-8") as handle:
            handle.write("premium_upgrade=success\n")

    def upload_custom_sound(self) -> None:
        if not self.state_store.get("is_premium", False):
            QMessageBox.information(self, "Premium Only", "Custom sounds are available only in the premium plan.")
            return
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose a WAV sound",
            str(Path.home()),
            "WAV Files (*.wav)",
        )
        if not file_path:
            return
        source = Path(file_path)
        target = self.settings.custom_sounds_dir / source.name
        shutil.copy2(source, target)
        self._refresh_sound_list()
        index = self.sound_combo.findData(f"custom/{source.name}")
        if index >= 0:
            self.sound_combo.setCurrentIndex(index)
        QMessageBox.information(self, "Uploaded", "Your custom sound has been added to SlapWin.")

    def show_normal(self) -> None:
        self.show()
        self.raise_()
        self.activateWindow()

    def on_tray_activated(self, reason) -> None:
        if reason == self.tray.Trigger:
            self.show_normal()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._allow_close:
            event.accept()
            return
        event.ignore()
        self.hide()
        self.tray.showMessage(
            "SlapWin",
            "SlapWin is still running in the system tray and listening in the background.",
            self.icon,
            2000,
        )

    def exit_app(self) -> None:
        self.stop_listening()
        self.tray.hide()
        self._allow_close = True
        self.close()
        app = QApplication.instance()
        if app:
            app.quit()

import sys
import os

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QListWidget, QLabel,
    QFileDialog, QSlider, QComboBox, QMessageBox
)
from PySide6.QtMultimedia import (
    QMediaPlayer, QAudioOutput, QMediaDevices
)


class FreeSon(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("free.son")
        self.resize(900, 600)

        self.files = []

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)

        self.audio.setVolume(0.7)

        self.create_interface()
        self.load_devices()

    def create_interface(self):
        central = QWidget()
        self.setCentralWidget(central)

        main = QVBoxLayout(central)
        main.setContentsMargins(22, 20, 22, 20)
        main.setSpacing(14)

        title = QLabel("free.son")
        title.setStyleSheet(
            "font-size: 30px; font-weight: bold; color: #ffffff;"
        )
        main.addWidget(title)

        subtitle = QLabel("Your free soundboard")
        subtitle.setStyleSheet("color: #999999; font-size: 13px;")
        main.addWidget(subtitle)

        self.sound_list = QListWidget()
        self.sound_list.setStyleSheet("""
            QListWidget {
                background: #242424;
                color: white;
                border: 1px solid #404040;
                border-radius: 8px;
                padding: 8px;
                font-size: 15px;
            }
            QListWidget::item {
                padding: 12px;
            }
            QListWidget::item:selected {
                background: #405b91;
                border-radius: 5px;
            }
        """)
        self.sound_list.itemDoubleClicked.connect(
            lambda _: self.play_sound()
        )
        main.addWidget(self.sound_list)

        buttons = QHBoxLayout()

        self.add_button = QPushButton("+ Add sounds")
        self.play_button = QPushButton("▶ Play")
        self.pause_button = QPushButton("Ⅱ Pause")
        self.stop_button = QPushButton("■ Stop")
        self.remove_button = QPushButton("Remove")

        for button in [
            self.add_button,
            self.play_button,
            self.pause_button,
            self.stop_button,
            self.remove_button
        ]:
            button.setMinimumHeight(42)
            button.setStyleSheet("""
                QPushButton {
                    background: #343434;
                    color: white;
                    border: 1px solid #505050;
                    border-radius: 6px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background: #505050;
                }
            """)
            buttons.addWidget(button)

        main.addLayout(buttons)

        volume_row = QHBoxLayout()

        volume_label = QLabel("Volume")
        volume_label.setStyleSheet("color: white;")

        self.volume_slider = QSlider()
        self.volume_slider.setOrientation(
            self.volume_slider.orientation()
        )
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.valueChanged.connect(
            lambda value: self.audio.setVolume(value / 100)
        )

        volume_row.addWidget(volume_label)
        volume_row.addWidget(self.volume_slider)

        main.addLayout(volume_row)

        device_label = QLabel("Audio output device:")
        device_label.setStyleSheet("color: white;")
        main.addWidget(device_label)

        self.device_box = QComboBox()
        self.device_box.setStyleSheet("""
            QComboBox {
                background: #343434;
                color: white;
                padding: 10px;
                border-radius: 6px;
            }
        """)
        self.device_box.currentIndexChanged.connect(
            self.change_device
        )
        main.addWidget(self.device_box)

        self.status = QLabel("Ready")
        self.status.setStyleSheet("color: #8eaa8e;")
        main.addWidget(self.status)

        self.add_button.clicked.connect(self.add_sounds)
        self.play_button.clicked.connect(self.play_sound)
        self.pause_button.clicked.connect(self.player.pause)
        self.stop_button.clicked.connect(self.player.stop)
        self.remove_button.clicked.connect(self.remove_sound)

        self.setStyleSheet("QMainWindow { background: #181818; }")

    def load_devices(self):
        self.device_box.blockSignals(True)
        self.device_box.clear()

        self.devices = QMediaDevices.audioOutputs()

        for device in self.devices:
            self.device_box.addItem(device.description)

        self.device_box.blockSignals(False)

        if self.devices:
            self.audio.setDevice(self.devices[0])

    def change_device(self, index):
        if 0 <= index < len(self.devices):
            self.audio.setDevice(self.devices[index])
            self.status.setText(
                "Output: " + self.devices[index].description
            )

    def add_sounds(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Add audio files",
            "",
            "Audio files (*.mp3 *.wav *.ogg *.flac)"
        )

        for path in paths:
            if path not in self.files:
                self.files.append(path)
                self.sound_list.addItem(os.path.basename(path))

        self.status.setText(
            f"Sounds loaded: {len(self.files)}"
        )

    def play_sound(self):
        index = self.sound_list.currentRow()

        if index < 0 or index >= len(self.files):
            self.status.setText("Select a sound first")
            return

        self.player.stop()
        self.player.setSource(
            QUrl.fromLocalFile(self.files[index])
        )
        self.player.play()

        self.status.setText(
            "Playing: " + os.path.basename(self.files[index])
        )

    def remove_sound(self):
        index = self.sound_list.currentRow()

        if index < 0:
            return

        self.player.stop()
        self.sound_list.takeItem(index)
        self.files.pop(index)

        self.status.setText("Sound removed")


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = FreeSon()
    window.show()

    sys.exit(app.exec())
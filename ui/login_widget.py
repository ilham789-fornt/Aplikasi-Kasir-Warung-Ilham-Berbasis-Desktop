from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont


class LoginWidget(QWidget):
    """Widget untuk login dengan PIN"""

    # Signal untuk emit ketika login berhasil
    login_berhasil = pyqtSignal(int)  # Emit id_kasir

    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.setup_ui()

    def setup_ui(self):
        """Setup UI login"""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        # Header
        label_header = QLabel("APLIKASI KASIR")
        label_header.setObjectName("headerLogin")
        label_header.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Subtitle
        label_subtitle = QLabel("Masukkan PIN untuk melanjutkan")
        label_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_subtitle.setObjectName("subtitleLogin")

        # Input PIN
        self.input_pin = QLineEdit()
        self.input_pin.setPlaceholderText("Masukkan PIN 4 digit")
        self.input_pin.setMaxLength(4)
        self.input_pin.setEchoMode(QLineEdit.EchoMode.Password)
        self.input_pin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.input_pin.setObjectName("inputPin")
        self.input_pin.returnPressed.connect(self.proses_login)

        # Tombol Masuk
        self.tombol_masuk = QPushButton("MASUK")
        self.tombol_masuk.setObjectName("tombolMasuk")
        self.tombol_masuk.clicked.connect(self.proses_login)

        # Info PIN default
        label_info = QLabel("Semoga Laris Manis!")
        label_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_info.setStyleSheet("color: #ffffff; font-size: 16px;")

        # Add widgets
        layout.addStretch()
        layout.addWidget(label_header)
        layout.addWidget(label_subtitle)
        layout.addSpacing(30)
        layout.addWidget(self.input_pin)
        layout.addWidget(self.tombol_masuk)
        layout.addSpacing(10)
        layout.addWidget(label_info)
        layout.addStretch()

        self.setLayout(layout)

    def proses_login(self):
        """Proses validasi PIN"""
        pin = self.input_pin.text().strip()

        # Validasi input
        if not pin:
            QMessageBox.warning(
                self,
                "Input Kosong",
                "Mohon masukkan PIN!"
            )
            return

        if len(pin) != 4 or not pin.isdigit():
            QMessageBox.warning(
                self,
                "PIN Invalid",
                "PIN harus 4 digit angka!"
            )
            return

        # Validasi PIN ke database
        id_kasir = self.db_manager.validasi_pin(pin)

        if id_kasir:
            # Login berhasil
            self.login_berhasil.emit(id_kasir)
            self.input_pin.clear()
        else:
            # Login gagal
            QMessageBox.critical(
                self,
                "Login Gagal",
                "PIN yang Anda masukkan salah!"
            )
            self.input_pin.clear()
            self.input_pin.setFocus()

    def showEvent(self, event):
        """Override show event untuk focus ke input PIN"""
        super().showEvent(event)
        self.input_pin.setFocus()

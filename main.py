import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QStackedWidget, QLabel,
    QMessageBox, QInputDialog, QLineEdit
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from db_manager import DatabaseManager
from ui.login_widget import LoginWidget
from ui.dashboard_widget import DashboardWidget
from ui.kelola_produk_widget import KelolaProdukWidget
from ui.riwayat_widget import RiwayatWidget


class MainWindow(QMainWindow):
    """Main window aplikasi kasir"""

    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.id_kasir = None
        self.setup_ui()
        # self.load_stylesheet()

    def setup_ui(self):
        """Setup UI main window"""
        self.setWindowTitle("Aplikasi Kasir Ilham")
        self.setMinimumSize(1200, 700)
        self.showMaximized()

        # Widget utama
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout utama
        self.main_layout = QVBoxLayout()
        central_widget.setLayout(self.main_layout)

        # Header (hidden by default)
        self.header_widget = self.buat_header()
        self.header_widget.setVisible(False)

        # Stacked widget untuk switching pages
        self.stacked_widget = QStackedWidget()

        # Pages
        self.login_page = LoginWidget(self.db_manager)
        self.login_page.login_berhasil.connect(self.on_login_berhasil)

        # Placeholder untuk halaman lain (akan dibuat setelah login)
        self.dashboard_page = None
        self.kelola_produk_page = None
        self.riwayat_page = None

        # Add login page
        self.stacked_widget.addWidget(self.login_page)

        # Add to layout
        self.main_layout.addWidget(self.header_widget)
        self.main_layout.addWidget(self.stacked_widget)

    def buat_header(self):
        """Buat header dengan menu navigasi"""
        header = QWidget()
        header.setObjectName("headerApp")
        header.setFixedHeight(70)

        layout = QHBoxLayout()

        # Label app name
        label_app = QLabel("APLIKASI KASIR ILHAM")

        # Menu buttons
        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_dashboard.setObjectName("tombolMenu")
        self.btn_dashboard.clicked.connect(self.tampilkan_dashboard)

        self.btn_kelola = QPushButton("Kelola Produk")
        self.btn_kelola.setObjectName("tombolMenu")
        self.btn_kelola.clicked.connect(self.tampilkan_kelola_produk)

        self.btn_riwayat = QPushButton("Riwayat dan Laporan")
        self.btn_riwayat.setObjectName("tombolMenu")
        self.btn_riwayat.clicked.connect(self.tampilkan_riwayat)

        # Spacer
        layout.addWidget(label_app)
        layout.addStretch()
        layout.addWidget(self.btn_dashboard)
        layout.addWidget(self.btn_kelola)
        layout.addWidget(self.btn_riwayat)

        # Tombol tutup toko
        self.btn_tutup_toko = QPushButton("Tutup Toko")
        self.btn_tutup_toko.setObjectName("tombolLogout")
        self.btn_tutup_toko.clicked.connect(self.tutup_toko)
        layout.addWidget(self.btn_tutup_toko)

        header.setLayout(layout)
        return header

    def on_login_berhasil(self, id_kasir):
        """Handler ketika login berhasil"""
        self.id_kasir = id_kasir

        # Inisialisasi halaman-halaman
        self.dashboard_page = DashboardWidget(self.db_manager, self.id_kasir)
        self.dashboard_page.refresh_requested.connect(self.refresh_semua_data)

        self.kelola_produk_page = KelolaProdukWidget(self.db_manager)

        self.riwayat_page = RiwayatWidget(self.db_manager)

        # Clear stacked widget dan add halaman baru
        while self.stacked_widget.count() > 0:
            self.stacked_widget.removeWidget(self.stacked_widget.widget(0))

        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.kelola_produk_page)
        self.stacked_widget.addWidget(self.riwayat_page)

        # Show header dan dashboard
        self.header_widget.setVisible(True)
        self.stacked_widget.setCurrentWidget(self.dashboard_page)

    def tampilkan_dashboard(self):
        """Tampilkan halaman dashboard"""
        if self.dashboard_page:
            self.dashboard_page.refresh_data()
            self.stacked_widget.setCurrentWidget(self.dashboard_page)

    def tampilkan_kelola_produk(self):
        """Tampilkan halaman kelola produk"""
        if self.kelola_produk_page:
            self.kelola_produk_page.refresh_tabel()
            self.stacked_widget.setCurrentWidget(self.kelola_produk_page)

    def tampilkan_riwayat(self):
        """Tampilkan halaman riwayat"""
        if self.riwayat_page:
            self.riwayat_page.refresh_data()
            self.stacked_widget.setCurrentWidget(self.riwayat_page)

    def refresh_semua_data(self):
        """Refresh data di semua halaman"""
        if self.dashboard_page:
            self.dashboard_page.refresh_data()
        if self.kelola_produk_page:
            self.kelola_produk_page.refresh_tabel()
        if self.riwayat_page:
            self.riwayat_page.refresh_data()

    def tutup_toko(self):
        """Proses tutup toko dengan PIN"""
        # Konfirmasi dengan PIN
        pin, ok = QInputDialog.getText(
            self,
            "Tutup Toko",
            "Masukkan PIN untuk tutup toko:",
            QLineEdit.EchoMode.Password
        )

        if not ok or not pin:
            return

        # Validasi PIN
        id_kasir = self.db_manager.validasi_pin(pin)

        if not id_kasir:
            QMessageBox.critical(
                self,
                "PIN Salah",
                "PIN yang Anda masukkan salah!"
            )
            return

        # Hitung pendapatan hari ini
        jumlah_transaksi, total_pendapatan = self.db_manager.hitung_pendapatan_hari_ini()

        # Konfirmasi tutup toko
        pesan = f"LAPORAN HARI INI\n\n"
        pesan += f"Jumlah Transaksi: {jumlah_transaksi}\n"
        pesan += f"Total Pendapatan: Rp {total_pendapatan:,.0f}".replace(",", ".")
        pesan += f"\n\nYakin ingin tutup toko?"

        reply = QMessageBox.question(
            self,
            "Konfirmasi Tutup Toko",
            pesan,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Simpan laporan
            success = self.db_manager.tutup_toko()

            if success:
                QMessageBox.information(
                    self,
                    "Tutup Toko Berhasil",
                    "Laporan harian telah disimpan.\nTerima kasih!"
                )

                # Logout - kembali ke halaman login
                self.logout()
            else:
                QMessageBox.critical(
                    self,
                    "Gagal",
                    "Gagal menyimpan laporan!"
                )

    def logout(self):
        """Logout dan kembali ke halaman login"""
        self.id_kasir = None

        # Clear halaman
        self.dashboard_page = None
        self.kelola_produk_page = None
        self.riwayat_page = None

        # Clear stacked widget
        while self.stacked_widget.count() > 0:
            self.stacked_widget.removeWidget(self.stacked_widget.widget(0))

        # Add login page kembali
        self.login_page = LoginWidget(self.db_manager)
        self.login_page.login_berhasil.connect(self.on_login_berhasil)
        self.stacked_widget.addWidget(self.login_page)

        # Hide header
        self.header_widget.setVisible(False)

    def closeEvent(self, event):
        """Override close event untuk konfirmasi"""
        if self.id_kasir:
            reply = QMessageBox.question(
                self,
                "Konfirmasi Keluar",
                "Yakin ingin keluar aplikasi?\n\nPastikan sudah tutup toko jika shift selesai.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Main function"""
    app = QApplication(sys.argv)

    # Set application style
    app.setStyle("Fusion")
    try:
        def resource_path(rel_path):
            base = getattr(sys, "_MEIPASS", os.path.abspath("."))
            return os.path.join(base, rel_path)

        with open(resource_path("styles.qss"), "r", encoding="utf-8") as f:
            app.setStyleSheet(f.read())
    except FileNotFoundError:
        print("Warning: styles.qss tidak ditemukan")

    # Create dan show main window
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

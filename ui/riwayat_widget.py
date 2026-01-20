from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QTabWidget,
    QMessageBox, QPushButton, QHBoxLayout,
)
from PyQt6.QtCore import Qt


class RiwayatWidget(QWidget):
    """Widget untuk riwayat transaksi dan laporan"""

    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.setup_ui()

    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout()

        # Header
        label_header = QLabel("RIWAYAT & LAPORAN")
        label_header.setObjectName("headerPage")

        # Tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setObjectName("tabWidget")

        # Tab riwayat transaksi
        self.tab_riwayat = self.buat_tab_riwayat()
        self.tab_widget.addTab(self.tab_riwayat, "Riwayat Transaksi")
        self.tab_riwayat.setObjectName("headerRiwayatLaporan")

        # Tab laporan harian
        self.tab_laporan = self.buat_tab_laporan()
        self.tab_widget.addTab(self.tab_laporan, "Laporan Harian")

        # Add widgets
        layout.addWidget(label_header)
        layout.addWidget(self.tab_widget)

        self.setLayout(layout)

        # Load data
        self.muat_riwayat()
        self.muat_laporan()

    def buat_tab_riwayat(self):
        """Buat tab riwayat transaksi"""
        widget = QWidget()
        layout = QVBoxLayout()

        self.tabel_riwayat = QTableWidget()
        self.tabel_riwayat.setColumnCount(6)
        self.tabel_riwayat.setObjectName("headerRiwayat")
        self.tabel_riwayat.setHorizontalHeaderLabels(
            ["ID", "Tanggal","Produk", "Total", "Bayar", "Kembalian"]
        )
        self.tabel_riwayat.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        self.tabel_riwayat.setColumnWidth(0, 60)
        self.tabel_riwayat.setColumnWidth(1, 150)
        self.tabel_riwayat.setColumnWidth(3, 120)
        self.tabel_riwayat.setColumnWidth(4, 120)
        self.tabel_riwayat.setColumnWidth(5, 120)
        self.tabel_riwayat.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.tabel_riwayat.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        layout.addWidget(self.tabel_riwayat)

        widget.setLayout(layout)
        return widget

    def buat_tab_laporan(self):
        """Buat tab laporan harian"""
        widget = QWidget()
        layout = QVBoxLayout()

        self.tabel_laporan = QTableWidget()
        self.tabel_laporan.setColumnCount(4)
        self.tabel_laporan.setObjectName("headerRiwayat")
        self.tabel_laporan.setHorizontalHeaderLabels(
            ["Tanggal", "Jumlah Transaksi", "Total Pendapatan", "Waktu Tutup"]
        )
        self.tabel_laporan.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.tabel_laporan.setColumnWidth(1, 150)
        self.tabel_laporan.setColumnWidth(2, 150)
        self.tabel_laporan.setColumnWidth(3, 180)
        self.tabel_laporan.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        layout.addWidget(self.tabel_laporan)

        widget.setLayout(layout)
        return widget

    def muat_riwayat(self):
        """Muat riwayat transaksi"""
        transaksi_list = self.db_manager.ambil_riwayat_transaksi()
        self.tabel_riwayat.setRowCount(len(transaksi_list))

        for row, transaksi in enumerate(transaksi_list):
            # ID
            id_item = QTableWidgetItem(str(transaksi.id_transaksi))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabel_riwayat.setItem(row, 0, id_item)

            # Waktu
            self.tabel_riwayat.setItem(
                row, 1, QTableWidgetItem(str(transaksi.waktu_transaksi))
            )

            # Produk
            detail_list = self.db_manager.ambil_detail_transaksi(transaksi.id_transaksi)
            produk_names = []
            for detail in detail_list:
                produk_names.append(f"{detail.nama_produk} (x{detail.jumlah})")
            produk_text = ", ".join(produk_names)
            self.tabel_riwayat.setItem(row, 2, QTableWidgetItem(produk_text))

            # Total
            total_item = QTableWidgetItem(transaksi.format_total())
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_riwayat.setItem(row, 3, total_item)

            # Bayar
            bayar_item = QTableWidgetItem(transaksi.format_uang_bayar())
            bayar_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_riwayat.setItem(row, 4, bayar_item)

            # Kembalian
            kembalian_item = QTableWidgetItem(transaksi.format_kembalian())
            kembalian_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_riwayat.setItem(row, 5, kembalian_item)

    def muat_laporan(self):
        """Muat laporan harian"""
        laporan_list = self.db_manager.ambil_laporan_harian()
        self.tabel_laporan.setRowCount(len(laporan_list))

        for row, laporan in enumerate(laporan_list):
            # Tanggal
            self.tabel_laporan.setItem(
                row, 0, QTableWidgetItem(laporan.tanggal)
            )

            # Jumlah transaksi
            jumlah_item = QTableWidgetItem(str(laporan.total_transaksi))
            jumlah_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabel_laporan.setItem(row, 1, jumlah_item)

            # Total pendapatan
            pendapatan_item = QTableWidgetItem(laporan.format_pendapatan())
            pendapatan_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_laporan.setItem(row, 2, pendapatan_item)

            # Waktu tutup
            self.tabel_laporan.setItem(
                row, 3, QTableWidgetItem(str(laporan.waktu_tutup_toko))
            )

    def refresh_data(self):
        """Refresh semua data"""
        self.muat_riwayat()
        self.muat_laporan()

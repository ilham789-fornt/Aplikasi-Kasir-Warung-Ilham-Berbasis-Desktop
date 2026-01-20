from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView,QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class CheckoutDialog(QDialog):
    """Dialog untuk proses checkout dan pembayaran"""

    def __init__(self, keranjang, total_harga, parent=None):
        super().__init__(parent)
        self.keranjang = keranjang
        self.total_harga = total_harga
        self.uang_bayar = 0
        self.kembalian = 0
        self.setup_ui()

    def setup_ui(self):
        """Setup UI dialog"""
        self.setWindowTitle("Pembayaran")
        self.setMinimumWidth(700)
        self.setMinimumHeight(650)

        layout = QVBoxLayout()

        # Header
        label_header = QLabel("CHECKOUT PEMBAYARAN")
        label_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_header.setObjectName("headerDialog")

        # Tabel item belanja
        label_items = QLabel("Daftar Belanja:")
        label_items.setObjectName("labelSection")

        self.tabel_items = QTableWidget()
        self.tabel_items.setColumnCount(4)
        self.tabel_items.setObjectName("headercheckout")
        self.tabel_items.setHorizontalHeaderLabels(
            ["Produk", "Harga", "Jumlah", "Subtotal"]
        )
        self.tabel_items.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.tabel_items.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.muat_items()

        # Total harga
        layout_total = QHBoxLayout()
        label_total_text = QLabel("TOTAL HARGA:")
        label_total_text.setObjectName("labelTotalText")
        self.label_total = QLabel(self.format_rupiah(self.total_harga))
        self.label_total.setObjectName("labelTotalValue")
        layout_total.addWidget(label_total_text)
        layout_total.addStretch()
        layout_total.addWidget(self.label_total)

        # Input uang bayar
        label_bayar = QLabel("Uang Pembayaran:")
        self.input_uang_bayar = QLineEdit()
        self.input_uang_bayar.setPlaceholderText("Masukkan jumlah uang...")
        self.input_uang_bayar.setObjectName("inputUangBayar")
        self.input_uang_bayar.textChanged.connect(self.hitung_kembalian)

        # Kembalian
        layout_kembalian = QHBoxLayout()
        label_kembalian_text = QLabel("KEMBALIAN:")
        label_kembalian_text.setObjectName("labelKembalianText")
        self.label_kembalian = QLabel("Rp 0")
        self.label_kembalian.setObjectName("labelKembalianValue")
        layout_kembalian.addWidget(label_kembalian_text)
        layout_kembalian.addStretch()
        layout_kembalian.addWidget(self.label_kembalian)

        # Tombol
        layout_tombol = QHBoxLayout()
        self.tombol_batal = QPushButton("Batal")
        self.tombol_batal.setObjectName("ButtonBatal")
        self.tombol_batal.clicked.connect(self.reject)

        self.tombol_bayar = QPushButton("KONFIRMASI PEMBAYARAN")
        self.tombol_bayar.setObjectName("ButtonKonfirmasi")
        self.tombol_bayar.clicked.connect(self.proses_pembayaran)

        layout_tombol.addWidget(self.tombol_batal)
        layout_tombol.addWidget(self.tombol_bayar)

        # Add all widgets
        layout.addWidget(label_header)
        layout.addSpacing(20)
        layout.addWidget(label_items)
        self.tabel_items.setMinimumHeight(250) 
        layout.addWidget(self.tabel_items)
        layout.addSpacing(5) 
        layout.addLayout(layout_total)
        layout.addSpacing(10) 
        layout.addWidget(label_bayar)
        layout.addWidget(self.input_uang_bayar)
        layout.addSpacing(5)  
        layout.addLayout(layout_kembalian)
        layout.addSpacing(10)  
        layout.addLayout(layout_tombol)

        self.setLayout(layout)

    def muat_items(self):
        """Muat items ke tabel"""
        self.tabel_items.setRowCount(len(self.keranjang))

        for row, item in enumerate(self.keranjang):
            # Nama produk
            self.tabel_items.setItem(
                row, 0, QTableWidgetItem(item.produk.nama_produk)
            )

            # Harga
            self.tabel_items.setItem(
                row, 1, QTableWidgetItem(item.produk.format_harga())
            )

            # Jumlah
            qty_item = QTableWidgetItem(str(item.jumlah))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabel_items.setItem(row, 2, qty_item)

            # Subtotal
            subtotal_item = QTableWidgetItem(item.format_subtotal())
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_items.setItem(row, 3, subtotal_item)

    def hitung_kembalian(self):
        """Hitung kembalian otomatis"""
        try:
            uang_text = self.input_uang_bayar.text().strip()
            if not uang_text:
                self.label_kembalian.setText("Rp 0")
                return

            self.uang_bayar = float(uang_text)
            self.kembalian = self.uang_bayar - self.total_harga

            if self.kembalian >= 0:
                self.label_kembalian.setText(self.format_rupiah(self.kembalian))
                self.label_kembalian.setStyleSheet("color: #4CAF50; font-weight: bold;")
            else:
                self.label_kembalian.setText(
                    f"Kurang {self.format_rupiah(abs(self.kembalian))}"
                )
                self.label_kembalian.setStyleSheet("color: #F44336; font-weight: bold;")

        except ValueError:
            self.label_kembalian.setText("Input tidak valid")
            self.label_kembalian.setStyleSheet("color: #F44336;")

    def proses_pembayaran(self):
        """Validasi dan proses pembayaran"""
        if not self.input_uang_bayar.text().strip():
            QMessageBox.warning(
                self,
                "Input Kosong",
                "Mohon masukkan jumlah uang pembayaran!"
            )
            return

        try:
            self.uang_bayar = float(self.input_uang_bayar.text().strip())
        except ValueError:
            QMessageBox.warning(
                self,
                "Input Invalid",
                "Jumlah uang harus berupa angka!"
            )
            return

        if self.uang_bayar < self.total_harga:
            QMessageBox.warning(
                self,
                "Uang Kurang",
                f"Uang pembayaran kurang!\nKurang: {self.format_rupiah(self.total_harga - self.uang_bayar)}"
            )
            return

        self.kembalian = self.uang_bayar - self.total_harga

        # Tampilkan ringkasan
        self.tampilkan_ringkasan()

    def tampilkan_ringkasan(self):
        """Tampilkan ringkasan pembayaran"""
        ringkasan = "=" * 40 + "\n"
        ringkasan += "DETAIL PEMBELIAN\n"
        ringkasan += "=" * 40 + "\n\n"

        for item in self.keranjang:
            ringkasan += f"{item.produk.nama_produk}\n"
            ringkasan += f"  {item.produk.format_harga()} x {item.jumlah} = {item.format_subtotal()}\n\n"

        ringkasan += "-" * 40 + "\n"
        ringkasan += f"TOTAL: {self.format_rupiah(self.total_harga)}\n"
        ringkasan += f"BAYAR: {self.format_rupiah(self.uang_bayar)}\n"
        ringkasan += f"KEMBALIAN: {self.format_rupiah(self.kembalian)}\n"
        ringkasan += "=" * 40 + "\n"

        msg = QMessageBox(self)
        msg.setWindowTitle("Detail Pembelian")
        msg.setIcon(QMessageBox.Icon.Information)

        # Gabungkan judul dan ringkasan agar langsung terlihat semua
        full_text = "PEMBAYARAN BERHASIL!\n\n" + ringkasan
        msg.setText(full_text)

        # Perbesar ukuran QMessageBox
        msg.showMaximized()

        msg.exec()

        # Accept dialog
        self.accept()

    @staticmethod
    def format_rupiah(nilai: float) -> str:
        """Format angka ke Rupiah"""
        return f"Rp {nilai:,.0f}".replace(",", ".")

    def get_data_pembayaran(self):
        """Return data pembayaran"""
        return {
            'uang_bayar': self.uang_bayar,
            'kembalian': self.kembalian
        }

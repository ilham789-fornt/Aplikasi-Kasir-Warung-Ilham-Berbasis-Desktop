from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QGridLayout,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from models import ItemKeranjang
from ui.checkout_dialog import CheckoutDialog


class DashboardWidget(QWidget):
    """Widget dashboard kasir utama"""

    # Signal untuk request refresh data
    refresh_requested = pyqtSignal()

    def __init__(self, db_manager, id_kasir):
        super().__init__()
        self.db_manager = db_manager
        self.id_kasir = id_kasir
        self.keranjang = []  # List[ItemKeranjang]
        self.setup_ui()
        self.muat_produk()

    def setup_ui(self):
        """Setup UI dashboard"""
        layout = QHBoxLayout()

        # Layout kiri - Daftar produk
        layout_kiri = QVBoxLayout()

        # Header
        label_header = QLabel("DASHBOARD KASIR")
        label_header.setObjectName("headerPage")

        label_produk = QLabel("Daftar Produk:")
        label_produk.setObjectName("labelSection")

        # Scroll area untuk produk
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setObjectName("scrollAreaProduk")

        self.widget_container = QWidget()
        self.grid_produk = QGridLayout()
        self.grid_produk.setSpacing(15)
        self.widget_container.setLayout(self.grid_produk)
        self.scroll_area.setWidget(self.widget_container)

        layout_kiri.addWidget(label_header)
        layout_kiri.addWidget(label_produk)
        layout_kiri.addWidget(self.scroll_area)

        # Layout kanan - Keranjang
        layout_kanan = self.buat_panel_keranjang()

        # Add ke layout utama
        layout.addLayout(layout_kiri, 7)  # 70% width
        layout.addLayout(layout_kanan, 3)  # 30% width

        self.setLayout(layout)

    def buat_panel_keranjang(self):
        """Buat panel keranjang belanja"""
        layout = QVBoxLayout()

        # Header keranjang
        label_keranjang = QLabel("KERANJANG BELANJA")
        label_keranjang.setObjectName("headerKeranjang")
        label_keranjang.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Scroll area untuk daftar item keranjang
        scroll_keranjang = QScrollArea()
        scroll_keranjang.setWidgetResizable(True)
        scroll_keranjang.setObjectName("scrollKeranjang")

        # Container untuk item keranjang
        self.container_keranjang = QWidget()
        self.layout_keranjang = QVBoxLayout()
        self.layout_keranjang.setSpacing(10)
        self.layout_keranjang.addStretch()
        self.container_keranjang.setLayout(self.layout_keranjang)
        scroll_keranjang.setWidget(self.container_keranjang)

        # Total harga
        frame_total = QFrame()
        frame_total.setObjectName("frameTotal")
        layout_total = QVBoxLayout()

        label_total_text = QLabel("TOTAL:")
        label_total_text.setObjectName("labelTotalText")
        label_total_text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.label_total = QLabel("Rp 0")
        self.label_total.setObjectName("labelTotalHarga")
        self.label_total.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout_total.addWidget(label_total_text)
        layout_total.addWidget(self.label_total)
        frame_total.setLayout(layout_total)

        # Tombol
        self.tombol_bayar = QPushButton("BAYAR")
        self.tombol_bayar.setObjectName("tombolBayar")
        self.tombol_bayar.clicked.connect(self.proses_checkout)
        self.tombol_bayar.setEnabled(False)

        self.tombol_bersihkan = QPushButton("Bersihkan Keranjang")
        self.tombol_bersihkan.setObjectName("tombolSecondary")
        self.tombol_bersihkan.clicked.connect(self.bersihkan_keranjang)

        layout.addWidget(label_keranjang)
        layout.addWidget(scroll_keranjang, 1)
        layout.addWidget(frame_total)
        layout.addWidget(self.tombol_bayar)
        layout.addWidget(self.tombol_bersihkan)

        return layout

    def muat_produk(self):
        """Muat dan tampilkan produk"""
        # Clear grid
        while self.grid_produk.count():
            item = self.grid_produk.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Ambil produk dari database
        produk_list = self.db_manager.ambil_semua_produk()

        # Tampilkan dalam grid (3 kolom)
        col = 0
        row = 0
        for produk in produk_list:
            kartu = self.buat_kartu_produk(produk)
            self.grid_produk.addWidget(kartu, row, col)

            col += 1
            if col >= 5:
                col = 0
                row += 1

    def buat_kartu_produk(self, produk):
        """Buat kartu produk"""
        kartu = QFrame()
        kartu.setObjectName("kartuProduk")
        kartu.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout()

        # Nama produk
        label_nama = QLabel(produk.nama_produk)
        label_nama.setObjectName("namaProduk")
        label_nama.setWordWrap(True)
        label_nama.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Harga
        label_harga = QLabel(produk.format_harga())
        label_harga.setObjectName("hargaProduk")
        label_harga.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Stok
        if produk.is_habis():
            label_stok = QLabel("HABIS")
            label_stok.setObjectName("labelHabis")
        else:
            label_stok = QLabel(f"Stok: {produk.stok}")
            label_stok.setObjectName("labelStok")

        label_stok.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Tombol tambah
        tombol_tambah = QPushButton("+ Keranjang")
        tombol_tambah.setObjectName("tombolTambah")

        if produk.is_habis():
            tombol_tambah.setEnabled(False)
            tombol_tambah.setText("Stok Habis")
        else:
            tombol_tambah.clicked.connect(
                lambda: self.tambah_ke_keranjang(produk)
            )

        layout.addWidget(label_nama)
        layout.addWidget(label_harga)
        layout.addWidget(label_stok)
        layout.addWidget(tombol_tambah)

        kartu.setLayout(layout)
        return kartu

    def tambah_ke_keranjang(self, produk):
        """Tambah produk ke keranjang"""
        # Cek apakah produk sudah ada di keranjang
        for item in self.keranjang:
            if item.produk.id_produk == produk.id_produk:
                # Cek stok
                if item.jumlah >= produk.stok:
                    QMessageBox.warning(
                        self,
                        "Stok Tidak Cukup",
                        f"Stok {produk.nama_produk} hanya tersisa {produk.stok}!"
                    )
                    return
                # Tambah qty
                item.jumlah += 1
                self.update_tabel_keranjang()
                return

        # Tambah item baru
        item_baru = ItemKeranjang(produk=produk, jumlah=1)
        self.keranjang.append(item_baru)
        self.update_tabel_keranjang()

    def hapus_dari_keranjang(self, index):
        """Hapus item dari keranjang"""
        if 0 <= index < len(self.keranjang):
            self.keranjang.pop(index)
            self.update_tabel_keranjang()

    def update_tabel_keranjang(self):
        """Update tampilan keranjang dengan widget custom"""
        # Hapus semua widget item yang ada
        while self.layout_keranjang.count() > 1:  # Sisakan stretch
            item = self.layout_keranjang.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Buat widget untuk setiap item
        total = 0
        for index, item in enumerate(self.keranjang):
            widget_item = self.buat_widget_item_keranjang(item, index)
            self.layout_keranjang.insertWidget(index, widget_item)
            total += item.subtotal()

        # Update label total
        self.label_total.setText(f"Rp {total:,.0f}".replace(",", "."))

        # Enable/disable tombol bayar
        self.tombol_bayar.setEnabled(len(self.keranjang) > 0)

    def buat_widget_item_keranjang(self, item, index):
        """Buat widget custom untuk satu item keranjang"""
        frame_item = QFrame()
        frame_item.setObjectName("frameItemKeranjang")
        frame_item.setFrameShape(QFrame.Shape.StyledPanel)

        layout_utama = QVBoxLayout()
        layout_utama.setContentsMargins(10, 10, 10, 10)
        layout_utama.setSpacing(8)

        # Baris 1: Nama produk (kiri) + Tombol Hapus (kanan)
        layout_header = QHBoxLayout()

        label_nama = QLabel(item.produk.nama_produk)
        label_nama.setObjectName("namaItemKeranjang")
        label_nama.setWordWrap(True)

        btn_hapus = QPushButton("✕")
        btn_hapus.setObjectName("btnHapusItemKeranjang")
        btn_hapus.setFixedSize(30, 30)
        btn_hapus.clicked.connect(lambda: self.hapus_dari_keranjang(index))

        layout_header.addWidget(label_nama, 1)
        layout_header.addWidget(btn_hapus)

        # Baris 2: Kontrol QTY (kiri) + Total Harga (kanan)
        layout_kontrol = QHBoxLayout()

        # Kontrol QTY dengan tombol +/-
        layout_qty = QHBoxLayout()
        layout_qty.setSpacing(5)

        btn_kurang = QPushButton("-")
        btn_kurang.setObjectName("btnQtyKeranjang")
        btn_kurang.setFixedSize(35, 35)
        btn_kurang.clicked.connect(lambda: self.kurang_qty(index))

        label_qty = QLabel(str(item.jumlah))
        label_qty.setObjectName("labelQtyKeranjang")
        label_qty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_qty.setFixedWidth(50)

        btn_tambah = QPushButton("+")
        btn_tambah.setObjectName("btnQtyKeranjang")
        btn_tambah.setFixedSize(35, 35)
        btn_tambah.clicked.connect(lambda: self.tambah_qty(index))

        layout_qty.addWidget(btn_kurang)
        layout_qty.addWidget(label_qty)
        layout_qty.addWidget(btn_tambah)

        # Total harga item
        label_total_item = QLabel(item.format_subtotal())
        label_total_item.setObjectName("totalItemKeranjang")
        label_total_item.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        layout_kontrol.addLayout(layout_qty)
        layout_kontrol.addStretch()
        layout_kontrol.addWidget(label_total_item)

        # Tambahkan ke layout utama
        layout_utama.addLayout(layout_header)
        layout_utama.addLayout(layout_kontrol)

        frame_item.setLayout(layout_utama)
        return frame_item

    def tambah_qty(self, index):
        """Tambah qty item di keranjang"""
        if 0 <= index < len(self.keranjang):
            item = self.keranjang[index]
            # Cek stok
            if item.jumlah >= item.produk.stok:
                QMessageBox.warning(
                    self,
                    "Stok Tidak Cukup",
                    f"Stok {item.produk.nama_produk} hanya tersisa {item.produk.stok}!"
                )
                return

            item.jumlah += 1
            self.update_tabel_keranjang()

    def kurang_qty(self, index):
        """Kurangi qty item di keranjang"""
        if 0 <= index < len(self.keranjang):
            item = self.keranjang[index]
            item.jumlah -= 1

            if item.jumlah <= 0:
                # Hapus item otomatis jika qty = 0
                self.hapus_dari_keranjang(index)
            else:
                self.update_tabel_keranjang()

    def bersihkan_keranjang(self):
        """Bersihkan semua item di keranjang"""
        if not self.keranjang:
            return

        reply = QMessageBox.question(
            self,
            "Konfirmasi",
            "Yakin ingin mengosongkan keranjang?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.keranjang.clear()
            self.update_tabel_keranjang()

    def proses_checkout(self):
        """Proses checkout pembayaran"""
        if not self.keranjang:
            return

        # Hitung total
        total_harga = sum(item.subtotal() for item in self.keranjang)

        # Buka dialog checkout
        dialog = CheckoutDialog(self.keranjang, total_harga, self)

        if dialog.exec():
            # Pembayaran berhasil
            data_pembayaran = dialog.get_data_pembayaran()

            # Simpan transaksi ke database
            id_transaksi = self.db_manager.simpan_transaksi(
                id_kasir=self.id_kasir,
                keranjang=self.keranjang,
                total_harga=total_harga,
                uang_bayar=data_pembayaran['uang_bayar'],
                kembalian=data_pembayaran['kembalian']
            )

            if id_transaksi:
                QMessageBox.information(
                    self,
                    "Transaksi Berhasil",
                    f"Transaksi #{id_transaksi} berhasil disimpan!"
                )

                # Bersihkan keranjang
                self.keranjang.clear()
                self.update_tabel_keranjang()

                # Refresh produk (update stok)
                self.muat_produk()

                # Emit signal refresh
                self.refresh_requested.emit()
            else:
                QMessageBox.critical(
                    self,
                    "Gagal",
                    "Gagal menyimpan transaksi!"
                )

    def refresh_data(self):
        """Refresh data produk"""
        self.muat_produk()

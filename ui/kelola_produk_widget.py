from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QLineEdit, QMessageBox, QHeaderView, QGroupBox,
    QFormLayout
)
from PyQt6.QtCore import Qt


class KelolaProdukWidget(QWidget):
    """Widget untuk kelola produk"""

    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.produk_edit = None  # Produk yang sedang diedit
        self.setup_ui()
        self.refresh_tabel()

    def setup_ui(self):
        """Setup UI"""
        layout = QVBoxLayout()

        # Header
        label_header = QLabel("KELOLA PRODUK")
        label_header.setObjectName("headerPage")

        # Form group
        group_form = QGroupBox("Form Produk")
        form_layout = QFormLayout()

        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Masukkan Nama produk")

        self.input_harga = QLineEdit()
        self.input_harga.setPlaceholderText("Masukkan Harga")

        self.input_stok = QLineEdit()
        self.input_stok.setPlaceholderText("Masukkan Jumlah Stok")

        form_layout.addRow("Nama Produk:", self.input_nama)
        form_layout.addRow("Harga:", self.input_harga)
        form_layout.addRow("Stok:", self.input_stok)

        group_form.setLayout(form_layout)

        # Tombol form
        layout_tombol_form = QHBoxLayout()
        self.tombol_simpan = QPushButton("Simpan Produk Baru")
        self.tombol_simpan.setObjectName("tombolPrimary")
        self.tombol_simpan.clicked.connect(self.simpan_produk)

        self.tombol_update = QPushButton("Update Produk")
        self.tombol_update.setObjectName("tombolSuccess")
        self.tombol_update.clicked.connect(self.update_produk)
        self.tombol_update.setVisible(False)

        self.tombol_batal = QPushButton("Batal Edit")
        self.tombol_batal.setObjectName("tombolSecondary")
        self.tombol_batal.clicked.connect(self.batal_edit)
        self.tombol_batal.setVisible(False)

        layout_tombol_form.addWidget(self.tombol_simpan)
        layout_tombol_form.addWidget(self.tombol_update)
        layout_tombol_form.addWidget(self.tombol_batal)
        layout_tombol_form.addStretch()

        # Tabel produk
        label_tabel = QLabel("Daftar Produk:")
        label_tabel.setObjectName("labelSection")

        self.tabel_produk = QTableWidget()
        self.tabel_produk.setColumnCount(5)
        self.tabel_produk.setObjectName("headerProduk")
        self.tabel_produk.setHorizontalHeaderLabels(
            ["ID", "Nama Produk", "Harga", "Stok", "Aksi"]
        )
        self.tabel_produk.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.tabel_produk.setColumnWidth(0, 50)
        self.tabel_produk.setColumnWidth(2, 120)
        self.tabel_produk.setColumnWidth(3, 80)
        self.tabel_produk.setColumnWidth(4, 200)
        self.tabel_produk.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        # Add widgets
        layout.addWidget(label_header)
        layout.addSpacing(10)
        layout.addWidget(group_form)
        layout.addLayout(layout_tombol_form)
        layout.addSpacing(20)
        layout.addWidget(label_tabel)
        layout.addWidget(self.tabel_produk)

        self.setLayout(layout)

    def refresh_tabel(self):
        """Refresh tabel produk"""
        produk_list = self.db_manager.ambil_semua_produk()
        self.tabel_produk.setRowCount(len(produk_list))

        for row, produk in enumerate(produk_list):
            # ID
            id_item = QTableWidgetItem(str(produk.id_produk))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabel_produk.setItem(row, 0, id_item)

            # Nama
            self.tabel_produk.setItem(
                row, 1, QTableWidgetItem(produk.nama_produk)
            )

            # Harga
            harga_item = QTableWidgetItem(produk.format_harga())
            harga_item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
            self.tabel_produk.setItem(row, 2, harga_item)

            # Stok
            stok_item = QTableWidgetItem(str(produk.stok))
            stok_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if produk.stok == 0:
                stok_item.setForeground(Qt.GlobalColor.red)
            self.tabel_produk.setItem(row, 3, stok_item)

            # Tombol aksi
            widget_aksi = QWidget()
            layout_aksi = QHBoxLayout()
            layout_aksi.setContentsMargins(5, 0, 5, 0)

            tombol_edit = QPushButton("Edit")
            tombol_edit.setObjectName("tombolEdit")
            tombol_edit.clicked.connect(
                lambda checked, p=produk: self.edit_produk(p)
            )

            tombol_hapus = QPushButton("Hapus")
            tombol_hapus.setObjectName("tombolHapus")
            tombol_hapus.clicked.connect(
                lambda checked, p=produk: self.hapus_produk(p)
            )

            layout_aksi.addWidget(tombol_edit)
            layout_aksi.addWidget(tombol_hapus)
            layout_aksi.addStretch()
            widget_aksi.setLayout(layout_aksi)

            self.tabel_produk.setCellWidget(row, 4, widget_aksi)

    def simpan_produk(self):
        """Simpan produk baru"""
        # Validasi input
        nama = self.input_nama.text().strip()
        harga_text = self.input_harga.text().strip()
        stok_text = self.input_stok.text().strip()

        if not nama or not harga_text or not stok_text:
            QMessageBox.warning(
                self,
                "Input Kosong",
                "Mohon isi semua Data!"
            )
            return

        try:
            harga = float(harga_text)
            stok = int(stok_text)

            if harga <= 0:
                raise ValueError("Harga harus lebih dari 0")

            if stok < 0:
                raise ValueError("Stok tidak boleh kosong")

        except ValueError as e:
            QMessageBox.warning(
                self,
                "Input Invalid",
                f"Input tidak valid: {str(e)}"
            )
            return

        # Simpan ke database
        success = self.db_manager.tambah_produk(nama, harga, stok)

        if success:
            QMessageBox.information(
                self,
                "Berhasil",
                "Produk berhasil ditambahkan!"
            )
            self.bersihkan_form()
            self.refresh_tabel()
        else:
            QMessageBox.critical(
                self,
                "Gagal",
                "Gagal menambahkan produk!"
            )

    def edit_produk(self, produk):
        """Load produk ke form untuk edit"""
        self.produk_edit = produk

        self.input_nama.setText(produk.nama_produk)
        self.input_harga.setText(str(int(produk.harga)))
        self.input_stok.setText(str(produk.stok))

        # Toggle tombol
        self.tombol_simpan.setVisible(False)
        self.tombol_update.setVisible(True)
        self.tombol_batal.setVisible(True)

    def update_produk(self):
        """Update produk yang sedang diedit"""
        if not self.produk_edit:
            return

        # Validasi input
        nama = self.input_nama.text().strip()
        harga_text = self.input_harga.text().strip()
        stok_text = self.input_stok.text().strip()

        if not nama or not harga_text or not stok_text:
            QMessageBox.warning(
                self,
                "Input Kosong",
                "Mohon isi semua data!"
            )
            return

        try:
            harga = float(harga_text)
            stok = int(stok_text)

            if harga <= 0:
                raise ValueError("Harga harus lebih dari 0")

            if stok < 0:
                raise ValueError("Stok tidak boleh kosong")

        except ValueError as e:
            QMessageBox.warning(
                self,
                "Input Invalid",
                f"Input tidak valid: {str(e)}"
            )
            return

        # Update ke database
        success = self.db_manager.perbarui_produk(
            self.produk_edit.id_produk, nama, harga, stok
        )

        if success:
            QMessageBox.information(
                self,
                "Berhasil",
                "Produk berhasil diupdate!"
            )
            self.batal_edit()
            self.refresh_tabel()
        else:
            QMessageBox.critical(
                self,
                "Gagal",
                "Gagal mengupdate produk!"
            )

    def hapus_produk(self, produk):
        """Hapus produk"""
        reply = QMessageBox.question(
            self,
            "Konfirmasi Hapus",
            f"Yakin ingin menghapus produk ? '{produk.nama_produk}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = self.db_manager.hapus_produk(produk.id_produk)

            if success:
                QMessageBox.information(
                    self,
                    "Berhasil",
                    "Produk berhasil dihapus!"
                )
                self.refresh_tabel()
            else:
                QMessageBox.critical(
                    self,
                    "Gagal",
                    "Gagal menghapus produk!"
                )

    def batal_edit(self):
        """Batal edit produk"""
        self.produk_edit = None
        self.bersihkan_form()

        # Toggle tombol
        self.tombol_simpan.setVisible(True)
        self.tombol_update.setVisible(False)
        self.tombol_batal.setVisible(False)

    def bersihkan_form(self):
        """Bersihkan form input"""
        self.input_nama.clear()
        self.input_harga.clear()
        self.input_stok.clear()

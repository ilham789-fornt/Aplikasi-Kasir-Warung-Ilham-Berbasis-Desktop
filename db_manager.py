import sqlite3
import hashlib
import os
import shutil
import sys
from datetime import datetime, date
from pathlib import Path
from typing import List, Optional, Tuple
from models import Produk, Transaksi, DetailTransaksi, LaporanHarian


class DatabaseManager:
    """Class untuk mengelola database SQLite"""

    def __init__(self, db_path: Optional[str] = None):
        """Inisialisasi database manager"""
        if db_path is None:
            db_path = str(self._default_db_path())
        self.db_path = db_path
        self._seed_database_if_needed()
        self.inisialisasi_database()

    def get_connection(self):
        """Buat koneksi ke database"""
        return sqlite3.connect(self.db_path)

    def _default_db_path(self) -> Path:
        """Lokasi default DB di AppData (Windows) atau home user."""
        appdata = os.getenv("APPDATA")
        if appdata:
            base_dir = Path(appdata) / "KasirApp"
        else:
            base_dir = Path.home() / ".kasir_app"
        base_dir.mkdir(parents=True, exist_ok=True)
        return base_dir / "database.db"

    def _seed_database_if_needed(self) -> None:
        """Copy database seed dari bundle jika belum ada DB lokal."""
        db_file = Path(self.db_path)
        if db_file.exists():
            return

        db_file.parent.mkdir(parents=True, exist_ok=True)

        if hasattr(sys, "_MEIPASS"):
            base_dir = Path(sys._MEIPASS)
        else:
            base_dir = Path(__file__).resolve().parent

        seed_path = base_dir / "database.db"
        if seed_path.exists():
            shutil.copy2(seed_path, db_file)

    def inisialisasi_database(self):
        """Buat tabel dan data awal"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Tabel kasir
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS kasir (
                id_kasir INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_kasir TEXT NOT NULL,
                pin_hash TEXT NOT NULL,
                dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Tabel produk
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS produk (
                id_produk INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_produk TEXT NOT NULL,
                harga REAL NOT NULL,
                stok INTEGER NOT NULL DEFAULT 0,
                dibuat_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                diperbarui_pada TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Tabel transaksi
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaksi (
                id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
                id_kasir INTEGER,
                total_harga REAL NOT NULL,
                uang_bayar REAL NOT NULL,
                kembalian REAL NOT NULL,
                waktu_transaksi TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_kasir) REFERENCES kasir(id_kasir)
            )
        """)

        # Tabel detail_transaksi
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS detail_transaksi (
                id_detail INTEGER PRIMARY KEY AUTOINCREMENT,
                id_transaksi INTEGER,
                id_produk INTEGER,
                nama_produk TEXT NOT NULL,
                harga_satuan REAL NOT NULL,
                jumlah INTEGER NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (id_transaksi) REFERENCES transaksi(id_transaksi),
                FOREIGN KEY (id_produk) REFERENCES produk(id_produk)
            )
        """)

        # Tabel laporan_harian
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS laporan_harian (
                id_laporan INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal DATE NOT NULL,
                total_transaksi INTEGER NOT NULL,
                total_pendapatan REAL NOT NULL,
                waktu_tutup_toko TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(tanggal)
            )
        """)

        conn.commit()

        # Buat data dummy jika belum ada
        self._buat_data_dummy(cursor, conn)

        conn.close()

    def _buat_data_dummy(self, cursor, conn):
        """Buat data dummy untuk testing"""
        # Cek apakah sudah ada kasir
        cursor.execute("SELECT COUNT(*) FROM kasir")
        if cursor.fetchone()[0] == 0:
            # Tambah kasir default dengan PIN 1234
            pin_hash = self.hash_pin("1234")
            cursor.execute(
                "INSERT INTO kasir (nama_kasir, pin_hash) VALUES (?, ?)",
                ("Admin Kasir", pin_hash)
            )

        # Cek apakah sudah ada produk
        cursor.execute("SELECT COUNT(*) FROM produk")
        if cursor.fetchone()[0] == 0:
            # Tambah produk dummy
            produk_dummy = [
                ("Indomie Goreng", 3500, 50),
                ("Aqua 600ml", 4000, 30),
                ("Teh Botol Sosro", 5000, 25),
                ("Chitato Sapi Panggang", 12000, 15),
                ("Susu Ultra Coklat", 8500, 20),
                ("Roti Tawar Sari Roti", 15000, 10),
                ("Biskuit Roma Kelapa", 6000, 0),
                ("Coca Cola 390ml", 7000, 40),
                ("Sampoerna Mild", 25000,10),
                ("Malboro Merah",30000,10),
                ("Indomie Kaldu",2800,50),
            ]

            cursor.executemany(
                "INSERT INTO produk (nama_produk, harga, stok) VALUES (?, ?, ?)",
                produk_dummy
            )

        conn.commit()

    @staticmethod
    def hash_pin(pin: str) -> str:
        """Hash PIN menggunakan SHA256"""
        return hashlib.sha256(pin.encode()).hexdigest()

    def validasi_pin(self, pin: str) -> Optional[int]:
        """
        Validasi PIN dan return id_kasir jika valid
        Return None jika PIN salah
        """
        pin_hash = self.hash_pin(pin)
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id_kasir FROM kasir WHERE pin_hash = ?",
            (pin_hash,)
        )
        result = cursor.fetchone()
        conn.close()

        return result[0] if result else None

    # ===== OPERASI PRODUK =====

    def ambil_semua_produk(self) -> List[Produk]:
        """Ambil semua produk dari database"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_produk, nama_produk, harga, stok,
                   dibuat_pada, diperbarui_pada
            FROM produk
            ORDER BY nama_produk
        """)

        rows = cursor.fetchall()
        conn.close()

        return [
            Produk(
                id_produk=row[0],
                nama_produk=row[1],
                harga=row[2],
                stok=row[3],
                dibuat_pada=row[4],
                diperbarui_pada=row[5]
            )
            for row in rows
        ]

    def ambil_produk_by_id(self, id_produk: int) -> Optional[Produk]:
        """Ambil produk berdasarkan ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_produk, nama_produk, harga, stok,
                   dibuat_pada, diperbarui_pada
            FROM produk
            WHERE id_produk = ?
        """, (id_produk,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return Produk(
                id_produk=row[0],
                nama_produk=row[1],
                harga=row[2],
                stok=row[3],
                dibuat_pada=row[4],
                diperbarui_pada=row[5]
            )
        return None

    def tambah_produk(self, nama_produk: str, harga: float, stok: int) -> bool:
        """Tambah produk baru"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO produk (nama_produk, harga, stok)
                VALUES (?, ?, ?)
            """, (nama_produk, harga, stok))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error tambah produk: {e}")
            return False

    def perbarui_produk(self, id_produk: int, nama_produk: str,
                        harga: float, stok: int) -> bool:
        """Update produk existing"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE produk
                SET nama_produk = ?, harga = ?, stok = ?,
                    diperbarui_pada = CURRENT_TIMESTAMP
                WHERE id_produk = ?
            """, (nama_produk, harga, stok, id_produk))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error update produk: {e}")
            return False

    def hapus_produk(self, id_produk: int) -> bool:
        """Hapus produk"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM produk WHERE id_produk = ?", (id_produk,))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error hapus produk: {e}")
            return False

    def kurangi_stok(self, id_produk: int, jumlah: int) -> bool:
        """Kurangi stok produk"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE produk
                SET stok = stok - ?,
                    diperbarui_pada = CURRENT_TIMESTAMP
                WHERE id_produk = ?
            """, (jumlah, id_produk))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error kurangi stok: {e}")
            return False

    # ===== OPERASI TRANSAKSI =====

    def simpan_transaksi(self, id_kasir: int, keranjang: list,
                        total_harga: float, uang_bayar: float,
                        kembalian: float) -> Optional[int]:
        """
        Simpan transaksi baru beserta detail items
        Return id_transaksi jika berhasil, None jika gagal
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # Insert header transaksi
            cursor.execute("""
                INSERT INTO transaksi
                (id_kasir, total_harga, uang_bayar, kembalian)
                VALUES (?, ?, ?, ?)
            """, (id_kasir, total_harga, uang_bayar, kembalian))

            id_transaksi = cursor.lastrowid

            # Insert detail transaksi dan update stok
            for item in keranjang:
                cursor.execute("""
                    INSERT INTO detail_transaksi
                    (id_transaksi, id_produk, nama_produk,
                     harga_satuan, jumlah, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    id_transaksi,
                    item.produk.id_produk,
                    item.produk.nama_produk,
                    item.produk.harga,
                    item.jumlah,
                    item.subtotal()
                ))

                # Update stok produk
                cursor.execute("""
                    UPDATE produk
                    SET stok = stok - ?,
                        diperbarui_pada = CURRENT_TIMESTAMP
                    WHERE id_produk = ?
                """, (item.jumlah, item.produk.id_produk))

            conn.commit()
            conn.close()
            return id_transaksi
        except Exception as e:
            print(f"Error simpan transaksi: {e}")
            return None

    def ambil_riwayat_transaksi(self, limit: int = 100) -> List[Transaksi]:
        """Ambil riwayat transaksi"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_transaksi, id_kasir, total_harga,
                   uang_bayar, kembalian, waktu_transaksi
            FROM transaksi
            ORDER BY waktu_transaksi DESC
            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()
        conn.close()

        return [
            Transaksi(
                id_transaksi=row[0],
                id_kasir=row[1],
                total_harga=row[2],
                uang_bayar=row[3],
                kembalian=row[4],
                waktu_transaksi=row[5]
            )
            for row in rows
        ]

    def ambil_detail_transaksi(self, id_transaksi: int) -> List[DetailTransaksi]:
        """Ambil detail item dari transaksi"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_detail, id_transaksi, id_produk, nama_produk,
                   harga_satuan, jumlah, subtotal
            FROM detail_transaksi
            WHERE id_transaksi = ?
        """, (id_transaksi,))

        rows = cursor.fetchall()
        conn.close()

        return [
            DetailTransaksi(
                id_detail=row[0],
                id_transaksi=row[1],
                id_produk=row[2],
                nama_produk=row[3],
                harga_satuan=row[4],
                jumlah=row[5],
                subtotal=row[6]
            )
            for row in rows
        ]

    # ===== OPERASI LAPORAN =====

    def ambil_laporan_harian(self) -> List[LaporanHarian]:
        """Ambil semua laporan harian"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_laporan, tanggal, total_transaksi,
                   total_pendapatan, waktu_tutup_toko
            FROM laporan_harian
            ORDER BY tanggal DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        return [
            LaporanHarian(
                id_laporan=row[0],
                tanggal=row[1],
                total_transaksi=row[2],
                total_pendapatan=row[3],
                waktu_tutup_toko=row[4]
            )
            for row in rows
        ]

    def hitung_pendapatan_hari_ini(self) -> Tuple[int, float]:
        """
        Hitung total transaksi dan pendapatan hari ini
        Return (jumlah_transaksi, total_pendapatan)
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        tanggal_hari_ini = date.today().isoformat()

        cursor.execute("""
            SELECT COUNT(*), COALESCE(SUM(total_harga), 0)
            FROM transaksi
            WHERE DATE(waktu_transaksi) = ?
        """, (tanggal_hari_ini,))

        result = cursor.fetchone()
        conn.close()

        return (result[0], result[1])

    def tutup_toko(self) -> bool:
        """
        Simpan laporan penutupan toko hari ini
        """
        try:
            tanggal_hari_ini = date.today().isoformat()
            jumlah_transaksi, total_pendapatan = self.hitung_pendapatan_hari_ini()

            conn = self.get_connection()
            cursor = conn.cursor()

            # Insert or replace laporan hari ini
            cursor.execute("""
                INSERT OR REPLACE INTO laporan_harian
                (tanggal, total_transaksi, total_pendapatan, waktu_tutup_toko)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """, (tanggal_hari_ini, jumlah_transaksi, total_pendapatan))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error tutup toko: {e}")
            return False

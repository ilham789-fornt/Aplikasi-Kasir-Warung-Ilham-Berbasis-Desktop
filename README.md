# Aplikasi Kasir Sederhana - PyQt6 + SQLite

## Struktur Folder Proyek

```
UAS - BETA/
├── main.py                  # Entry point aplikasi
├── db_manager.py           # Database handler dan semua query SQLite
├── models.py               # Dataclass untuk Produk, Transaksi, DetailTransaksi
├── ui/
│   ├── __init__.py
│   ├── login_widget.py     # Widget halaman PIN
│   ├── dashboard_widget.py # Widget dashboard utama
│   ├── kelola_produk_widget.py # Widget kelola produk (CRUD)
│   ├── riwayat_widget.py   # Widget riwayat transaksi
│   └── checkout_dialog.py  # Dialog checkout dan pembayaran
├── styles.qss              # File styling QSS
├── database.db             # Database SQLite (auto-generated)
├── DOKUMENTASI.md          # Dokumentasi lengkap
└── README.md               # File ini
```

## Cara Menjalankan

1. Install dependencies:
```bash
pip install PyQt6
```

2. Jalankan aplikasi:
```bash
python main.py
```

3. PIN default: **1234**

## Fitur Aplikasi

1. **Login dengan PIN** - Keamanan dengan hashed PIN
2. **Dashboard Kasir** - Tampilkan produk dengan stok
3. **Kelola Produk** - Tambah, update, hapus produk
4. **Checkout** - Keranjang belanja dengan kalkulasi otomatis
5. **Pembayaran Cash** - Input uang dan hitung kembalian
6. **Riwayat Transaksi** - Histori pembelian konsumen
7. **Laporan Harian** - Pendapatan per hari
8. **Tutup Toko** - Simpan laporan dengan PIN

## Flow Aplikasi

```
[PIN Login] → [Dashboard Kasir]
                    ↓
    ┌───────────────┼───────────────┐
    ↓               ↓               ↓
[Kelola Produk] [Checkout]  [Riwayat]
                    ↓
            [Pembayaran Cash]
                    ↓
            [Simpan Transaksi]
                    ↓
            [Update Stok]
```

## Database Schema

Lihat file `DOKUMENTASI.md` untuk DDL lengkap.

## Teknologi

- Python 3.8+
- PyQt6
- SQLite3
- QSS untuk styling

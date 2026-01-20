from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Produk:
    """Model untuk produk"""
    id_produk: int
    nama_produk: str
    harga: float
    stok: int
    dibuat_pada: Optional[datetime] = None
    diperbarui_pada: Optional[datetime] = None

    def is_habis(self) -> bool:
        """Cek apakah produk habis"""
        return self.stok <= 0

    def format_harga(self) -> str:
        """Format harga ke Rupiah"""
        return f"Rp {self.harga:,.0f}".replace(",", ".")


@dataclass
class ItemKeranjang:
    """Model untuk item di keranjang belanja"""
    produk: Produk
    jumlah: int

    def subtotal(self) -> float:
        """Hitung subtotal item"""
        return self.produk.harga * self.jumlah

    def format_subtotal(self) -> str:
        """Format subtotal ke Rupiah"""
        return f"Rp {self.subtotal():,.0f}".replace(",", ".")


@dataclass
class DetailTransaksi:
    """Model untuk detail transaksi"""
    id_detail: Optional[int]
    id_transaksi: int
    id_produk: int
    nama_produk: str
    harga_satuan: float
    jumlah: int
    subtotal: float


@dataclass
class Transaksi:
    """Model untuk transaksi"""
    id_transaksi: Optional[int]
    id_kasir: int
    total_harga: float
    uang_bayar: float
    kembalian: float
    waktu_transaksi: Optional[datetime] = None
    detail_items: Optional[list] = None

    def format_total(self) -> str:
        """Format total harga ke Rupiah"""
        return f"Rp {self.total_harga:,.0f}".replace(",", ".")

    def format_uang_bayar(self) -> str:
        """Format uang bayar ke Rupiah"""
        return f"Rp {self.uang_bayar:,.0f}".replace(",", ".")

    def format_kembalian(self) -> str:
        """Format kembalian ke Rupiah"""
        return f"Rp {self.kembalian:,.0f}".replace(",", ".")


@dataclass
class LaporanHarian:
    """Model untuk laporan harian"""
    id_laporan: Optional[int]
    tanggal: str
    total_transaksi: int
    total_pendapatan: float
    waktu_tutup_toko: Optional[datetime] = None

    def format_pendapatan(self) -> str:
        """Format pendapatan ke Rupiah"""
        return f"Rp {self.total_pendapatan:,.0f}".replace(",", ".")


@dataclass
class Kasir:
    """Model untuk kasir"""
    id_kasir: int
    nama_kasir: str
    pin_hash: str
    dibuat_pada: Optional[datetime] = None

"""Membuat data penjualan dummy dan menghitung ringkasannya."""
import numpy as np
import pandas as pd

PRODUK = {  # nama: (kategori, harga satuan dalam rupiah)
    "Laptop": ("Elektronik", 8_500_000),
    "Headphone": ("Elektronik", 450_000),
    "Smartphone": ("Elektronik", 3_500_000),
    "Keyboard": ("Aksesori", 350_000),
    "Mouse": ("Aksesori", 150_000),
    "Meja Kerja": ("Furnitur", 1_200_000),
    "Kursi Kantor": ("Furnitur", 950_000),
    "Blender": ("Peralatan Rumah", 400_000),
    "Kipas Angin": ("Peralatan Rumah", 300_000),
    "Kaos": ("Fashion", 90_000),
    "Sepatu": ("Fashion", 375_000),
    "Buku Tulis": ("Alat Tulis", 8_000),
    "Pulpen": ("Alat Tulis", 5_000),
}
WILAYAH = {  # 38 ibu kota provinsi
    "Sumatera": ["Banda Aceh", "Medan", "Padang", "Pekanbaru", "Tanjungpinang", "Jambi",
                 "Palembang", "Pangkalpinang", "Bengkulu", "Bandar Lampung"],
    "Jawa": ["Jakarta", "Serang", "Bandung", "Semarang", "Yogyakarta", "Surabaya"],
    "Bali & Nusa Tenggara": ["Denpasar", "Mataram", "Kupang"],
    "Kalimantan": ["Pontianak", "Palangka Raya", "Banjarbaru", "Samarinda", "Tanjung Selor"],
    "Sulawesi": ["Manado", "Gorontalo", "Palu", "Mamuju", "Makassar", "Kendari"],
    "Maluku": ["Ambon", "Sofifi"],
    "Papua": ["Jayapura", "Manokwari", "Sorong", "Nabire", "Wamena", "Merauke"],
}
KOTA = [kota for daftar in WILAYAH.values() for kota in daftar]
KOTA_KE_WILAYAH = {kota: w for w, daftar in WILAYAH.items() for kota in daftar}


def buat_data(jumlah=5000, seed=42):
    rng = np.random.default_rng(seed)
    hari = pd.date_range("2025-01-01", "2025-12-31")
    # akhir tahun dan pulau Jawa dibuat lebih ramai agar grafiknya bercerita
    bobot_hari = np.where(hari.month >= 11, 1.6, 1.0)
    bobot_kota = np.array([4.0 if KOTA_KE_WILAYAH[k] == "Jawa" else 1.0 for k in KOTA])
    df = pd.DataFrame({
        "tanggal": rng.choice(hari, jumlah, p=bobot_hari / bobot_hari.sum()),
        "produk": rng.choice(list(PRODUK), jumlah),
        "kota": rng.choice(KOTA, jumlah, p=bobot_kota / bobot_kota.sum()),
    })
    df["kategori"] = df["produk"].map(lambda p: PRODUK[p][0])
    df["harga"] = df["produk"].map(lambda p: PRODUK[p][1])
    # barang murah dibeli lebih banyak sekaligus
    maks = df["kategori"].map({"Alat Tulis": 50, "Fashion": 10}).fillna(5).astype(int)
    df["jumlah"] = rng.integers(1, maks + 1)
    df["total"] = df["jumlah"] * df["harga"]
    return df.sort_values("tanggal").reset_index(drop=True)


def ringkasan(df):
    transaksi = len(df)
    pendapatan = int(df["total"].sum())
    return {
        "pendapatan": pendapatan,
        "transaksi": transaksi,
        "unit": int(df["jumlah"].sum()),
        "rata_rata": pendapatan / transaksi if transaksi else 0,
    }


def per_bulan(df):
    return df.groupby(df["tanggal"].dt.strftime("%Y-%m"))["total"].sum()


def per_kolom(df, kolom):
    return df.groupby(kolom)["total"].sum().sort_values(ascending=False)


KOLOM_WAJIB = ["tanggal", "produk", "kota", "jumlah", "kategori", "harga"]


def baca_file(file, nama):
    """Membaca CSV/Excel unggahan. Memunculkan ValueError jika isinya tidak sesuai."""
    if nama.lower().endswith(".xlsx"):
        df = pd.read_excel(file, dtype=str)
    else:
        # sep=None: pemisah koma atau titik koma dideteksi otomatis
        df = pd.read_csv(file, sep=None, engine="python", encoding="utf-8-sig", dtype=str)
    df.columns = df.columns.astype(str).str.strip().str.lower()

    kurang = [k for k in KOLOM_WAJIB if k not in df.columns]
    if kurang:
        raise ValueError("Kolom tidak ditemukan: " + ", ".join(kurang))
    df = df[KOLOM_WAJIB].dropna(how="all")
    if df.empty:
        raise ValueError("File tidak berisi data.")
    if df.isna().any().any():
        raise ValueError("Ada sel yang kosong.")

    # Format yang diterima: 2025-01-31 atau 31/01/2025
    teks = df["tanggal"].astype(str).str.removesuffix(" 00:00:00")
    tanggal = pd.to_datetime(teks, format="ISO8601", errors="coerce")
    df["tanggal"] = tanggal.fillna(pd.to_datetime(teks, format="%d/%m/%Y", errors="coerce"))
    if df["tanggal"].isna().any():
        raise ValueError("Format tanggal harus 2025-01-31 atau 31/01/2025.")

    for kolom in ["jumlah", "harga"]:
        # hanya digit; "150.000" ditolak agar tidak terbaca sebagai 150
        angka = df[kolom].astype(str).str.strip()
        if not angka.str.fullmatch(r"\d+(\.0)?").all():
            raise ValueError(f"Kolom {kolom} harus bilangan bulat tanpa titik/Rp, contoh: 150000")
        df[kolom] = angka.astype(float).astype("int64")

    for kolom in ["produk", "kota", "kategori"]:
        df[kolom] = df[kolom].astype(str).str.strip()
    df["total"] = df["jumlah"] * df["harga"]
    return df.sort_values("tanggal").reset_index(drop=True)

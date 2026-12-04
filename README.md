# Dashboard Analisis Penjualan

Dashboard interaktif untuk melihat tren pendapatan, performa produk, dan kota.
**Data bawaan adalah data dummy.**

## Fitur
- Unggah CSV atau Excel (kolom: tanggal, produk, kota, jumlah, kategori, harga)
- Filter kota dan kategori
- Ringkasan pendapatan, transaksi, dan unit terjual
- Grafik tren bulanan, per produk, dan per kota
- Unduh data sebagai CSV

## Cara menjalankan
    pip install -r requirements.txt
    streamlit run app.py

## Tes
    python -m pytest

## Teknologi
Python, pandas, NumPy, Streamlit, pytest

import io

import pytest

from data import baca_file, buat_data, per_bulan, ringkasan


def test_total_sesuai():
    df = buat_data(100)
    assert (df["total"] == df["jumlah"] * df["harga"]).all()
    assert per_bulan(df).sum() == ringkasan(df)["pendapatan"]


def test_data_kosong():
    assert ringkasan(buat_data(10).iloc[0:0])["rata_rata"] == 0


def test_baca_csv_dan_excel():
    asli = buat_data(20)
    csv = io.StringIO(asli.to_csv(index=False, sep=";"))
    xlsx = io.BytesIO()
    asli.to_excel(xlsx, index=False)
    for file, nama in [(csv, "a.csv"), (xlsx, "a.xlsx")]:
        assert baca_file(file, nama)["total"].sum() == asli["total"].sum()


@pytest.mark.parametrize("isi", [
    "produk,kota\nMouse,Medan",
    "tanggal,produk,kota,jumlah,kategori,harga\n31/01/2025,Mouse,Medan,1,Aksesori,150.000",
])
def test_file_salah_ditolak(isi):
    with pytest.raises(ValueError):
        baca_file(io.StringIO(isi), "a.csv")

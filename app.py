"""Dashboard penjualan. Jalankan: streamlit run app.py"""
import altair as alt
import streamlit as st

from data import KOTA_KE_WILAYAH, baca_file, buat_data, per_bulan, per_kolom, ringkasan


WARNA = "#0F766E"


def rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def ringkas(angka):
    """Rp 1.250.000.000 -> Rp 1,25 M"""
    for batas, satuan in [(1e12, "T"), (1e9, "M"), (1e6, "jt")]:
        if angka >= batas:
            return f"Rp {angka / batas:.2f}".replace(".", ",") + f" {satuan}"
    return rupiah(angka)


def grafik_batang(wadah, judul, seri):
    """Batang horizontal, diurutkan dari yang terbesar."""
    tabel = seri.rename_axis("nama").reset_index(name="total")
    tabel["juta"] = tabel["total"] / 1e6
    chart = alt.Chart(tabel).mark_bar(color=WARNA, cornerRadiusEnd=3).encode(
        x=alt.X("juta:Q", title="Juta rupiah"),
        y=alt.Y("nama:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200, labelOverlap=False)),
        tooltip=[alt.Tooltip("nama:N", title="Nama"), alt.Tooltip("juta:Q", title="Juta Rp", format=",.1f")],
    ).properties(height=max(len(tabel) * 30, 160))
    with wadah.container(border=True):
        st.markdown(f"**{judul}**")
        st.altair_chart(chart, width="stretch")


def saring(data, label, kolom):
    """Filter pilihan ganda. Jika dikosongkan, semua data ditampilkan."""
    pilihan = st.sidebar.multiselect(label, sorted(data[kolom].unique()), placeholder="Semua")
    return data[data[kolom].isin(pilihan)] if pilihan else data


st.set_page_config(page_title="Dashboard Penjualan", layout="wide")
st.title("Analisis Penjualan")

file = st.sidebar.file_uploader("Unggah CSV / Excel", type=["csv", "xlsx"])
if file is None:
    st.caption("Menampilkan data dummy untuk keperluan portofolio.")
    df = st.cache_data(buat_data)()
else:
    try:
        df = baca_file(file, file.name)
    except Exception as e:
        st.error(f"File tidak bisa dibaca. {e}")
        st.stop()
    st.caption(f"Menampilkan data dari file: {file.name}")

df["wilayah"] = df["kota"].map(KOTA_KE_WILAYAH).fillna("Lainnya")

st.sidebar.header("Filter")
awal, akhir = df["tanggal"].min().date(), df["tanggal"].max().date()
rentang = st.sidebar.date_input("Rentang tanggal", (awal, akhir), min_value=awal, max_value=akhir)

data = df
if len(rentang) == 2:  # saat memilih, bisa baru satu tanggal
    data = data[data["tanggal"].dt.date.between(*rentang)]

# Filter bertingkat: pilihan di bawah mengikuti pilihan di atasnya
data = saring(data, "Wilayah", "wilayah")
data = saring(data, "Kota", "kota")
data = saring(data, "Kategori", "kategori")
data = saring(data, "Produk", "produk")

maks = int(df["total"].max())
minimal, maksimal = st.sidebar.slider("Nilai transaksi (Rp)", 0, max(maks, 1), (0, max(maks, 1)))
data = data[data["total"].between(minimal, maksimal)]

if data.empty:
    st.warning("Tidak ada data untuk filter ini.")
    st.stop()

r = ringkasan(data)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total pendapatan", ringkas(r["pendapatan"]), help=rupiah(r["pendapatan"]), border=True)
k2.metric("Transaksi", f"{r['transaksi']:,}".replace(",", "."), border=True)
k3.metric("Unit terjual", f"{r['unit']:,}".replace(",", "."), border=True)
k4.metric("Rata-rata transaksi", ringkas(r["rata_rata"]), help=rupiah(r["rata_rata"]), border=True)

tab_ringkasan, tab_wilayah, tab_data = st.tabs(["Ringkasan", "Wilayah", "Data"])

with tab_ringkasan:
    bulanan = per_bulan(data).rename_axis("bulan").reset_index(name="total")
    bulanan["juta"] = bulanan["total"] / 1e6
    tren = alt.Chart(bulanan).mark_line(color=WARNA, point=alt.OverlayMarkDef(color=WARNA)).encode(
        x=alt.X("bulan:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("juta:Q", title="Juta rupiah"),
        tooltip=[alt.Tooltip("bulan:O", title="Bulan"), alt.Tooltip("juta:Q", title="Juta Rp", format=",.1f")],
    ).properties(height=300)
    with st.container(border=True):
        st.markdown("**Pendapatan per bulan**")
        st.altair_chart(tren, width="stretch")
    kiri, kanan = st.columns(2)
    grafik_batang(kiri, "Kategori", per_kolom(data, "kategori"))
    grafik_batang(kanan, "Produk", per_kolom(data, "produk"))

with tab_wilayah:
    kiri, kanan = st.columns(2)
    grafik_batang(kiri, "Wilayah", per_kolom(data, "wilayah"))
    grafik_batang(kanan, "10 kota teratas", per_kolom(data, "kota").head(10))

with tab_data:
    st.dataframe(
        data, hide_index=True, width="stretch",
        column_config={
            "tanggal": st.column_config.DateColumn("tanggal", format="DD/MM/YYYY"),
            "harga": st.column_config.NumberColumn("harga (Rp)", format="localized"),
            "total": st.column_config.NumberColumn("total (Rp)", format="localized"),
        },
    )
    st.download_button("Unduh CSV", data.to_csv(index=False), "penjualan.csv", "text/csv")

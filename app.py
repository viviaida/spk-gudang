import pandas as pd
import streamlit as st

from metode import K, W, baca_data, saw

# Pengaturan halaman
st.set_page_config(
    page_title="SPK Gudang",
    layout="wide"
)

st.title("SPK Pemilihan Lokasi Gudang")
st.caption("Metode Simple Additive Weighting")

# Membaca dataset contoh
contoh = pd.read_csv("gudang.csv")

# Memilih sumber data
sumber = st.radio(
    "Sumber data",
    ["Isi manual", "Unggah file"]
)

# Input manual
if sumber == "Isi manual":

    data = st.data_editor(
        contoh,
        num_rows="dynamic",
        key="manual"
    )

# Input melalui file
else:

    file = st.file_uploader(
        "Pilih CSV atau Excel",
        type=["csv", "xlsx"]
    )

    if file is None:
        st.info("Unggah dataset sesuai format contoh.")
        st.stop()

    try:
        data = baca_data(file, file.name)

    except Exception as e:
        st.error(f"File tidak dapat dibaca: {e}")
        st.stop()

# Menampilkan data alternatif
st.subheader("Data alternatif")
st.dataframe(data)

# Memasukkan bobot
st.subheader("Bobot kriteria")

bobot = []

for c, v in zip(K, W):

    b = st.number_input(
        f"Bobot {c}",
        min_value=0.0,
        value=v,
        step=0.05
    )

    bobot.append(b)

st.caption(
    "Jarak: cost | Kepadatan: benefit | Harga: cost"
)

# Menjalankan algoritma SAW
try:
    R, hasil = saw(data, bobot)

except ValueError as e:
    st.error(str(e))
    st.stop()

# Menampilkan hasil normalisasi
st.subheader("Matriks normalisasi")
st.dataframe(R.round(4))

# Menampilkan ranking
st.subheader("Hasil peringkat")
st.dataframe(hasil.round(4))

# Menampilkan grafik
st.bar_chart(
    hasil.set_index("Alternatif")["Skor"]
)

# Menampilkan rekomendasi
terbaik = hasil.loc[
    hasil["Peringkat"] == 1,
    "Alternatif"
]

st.success(
    "Rekomendasi: " + ", ".join(terbaik)
)

# Mengunduh hasil
csv = hasil.to_csv(index=False)

st.download_button(
    "Unduh ranking CSV",
    csv,
    file_name="ranking.csv",
    mime="text/csv"
)

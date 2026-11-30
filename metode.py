import numpy as np
import pandas as pd

# Nama kriteria, atribut, dan bobot awal
K = ["Jarak", "Kepadatan", "Harga"]
ARAH = ["cost", "benefit", "cost"]
W = [0.4, 0.35, 0.25]


# Fungsi membaca CSV atau Excel
def baca_data(file, nama):
    if nama.lower().endswith(".xlsx"):
        return pd.read_excel(file, engine="openpyxl")

    if nama.lower().endswith(".csv"):
        return pd.read_csv(file)

    raise ValueError("Gunakan CSV atau XLSX.")


# Fungsi memeriksa data dan bobot
def validasi(data, bobot):

    kolom = ["Alternatif"] + K

    if data.empty or not set(kolom) <= set(data):
        raise ValueError("Data/kolom belum lengkap.")

    nama = data["Alternatif"].astype("string")
    nama = nama.str.strip()

    if (nama.isna().any() or nama.eq("").any()
            or nama.duplicated().any()):
        raise ValueError("Nama harus terisi dan unik.")

    X = data[K].apply(pd.to_numeric, errors="coerce")

    if (not np.isfinite(X.to_numpy(float)).all()
            or (X <= 0).any().any()):
        raise ValueError("Nilai harus angka positif.")

    w = np.asarray(bobot, dtype=float)

    if (w.shape != (len(K),)
            or not np.isfinite(w).all()
            or (w < 0).any() or w.sum() <= 0
            or not np.isfinite(w.sum())):
        raise ValueError("Bobot harus valid.")

    return nama, X, w / w.sum()


# Fungsi menghitung metode SAW
def saw(data, bobot):

    nama, X, w = validasi(data, bobot)

    R = X.copy()

    # Normalisasi benefit dan cost
    for c, arah in zip(K, ARAH):

        if arah == "benefit":
            R[c] = X[c] / X[c].max()
        else:
            R[c] = X[c].min() / X[c]

    # Menghitung skor preferensi
    skor = R.to_numpy() @ w

    # Membuat tabel hasil
    hasil = pd.DataFrame({
        "Alternatif": nama,
        "Skor": skor
    })

    # Menentukan peringkat
    hasil["Peringkat"] = hasil["Skor"].rank(
        ascending=False,
        method="min"
    ).astype(int)

    hasil = hasil.sort_values(
        ["Peringkat", "Alternatif"]
    )

    R["Alternatif"] = nama

    return R[["Alternatif"] + K], hasil

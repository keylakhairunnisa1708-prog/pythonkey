import streamlit as st
import pandas as pd
from datetime import datetime
import json
import os

st.set_page_config(page_title="Laporan Keuangan Harian", page_icon="💰", layout="centered")

FILE_DATA = "laporan_web.json"

# Fungsi muat & simpan data
def muat_data():
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, "r") as f:
            return json.load(f)
    return []

def simpan_data(data):
    with open(FILE_DATA, "w") as f:
        json.dump(data, f, indent=4)

if "transaksi" not in st.session_state:
    st.session_state.transaksi = muat_data()

# Judul Halaman
st.title("💰 Laporan Pemasukan & Pengeluaran Harian")
st.caption("Aplikasi Web Interaktif Berbasis Python (Streamlit)")

# Hitung Ringkasan
total_masuk = sum(t["Nominal"] for t in st.session_state.transaksi if t["Jenis"] == "Pemasukan")
total_keluar = sum(t["Nominal"] for t in st.session_state.transaksi if t["Jenis"] == "Pengeluaran")
sisa_saldo = total_masuk - total_keluar

# Kartu Ringkasan 3 Kolom
col1, col2, col3 = st.columns(3)
col1.metric("Total Pemasukan", f"Rp {total_masuk:,.0f}")
col2.metric("Total Pengeluaran", f"Rp {total_keluar:,.0f}")
col3.metric("Sisa Saldo", f"Rp {sisa_saldo:,.0f}")

st.divider()

# Form Input Transaksi
with st.form("form_transaksi", clear_on_submit=True):
    st.subheader("Tambah Catatan Baru")
    c1, c2 = st.columns(2)
    tanggal = c1.date_input("Tanggal", value=datetime.today())
    jenis = c2.selectbox("Jenis Transaksi", ["Pemasukan", "Pengeluaran"])
    keterangan = c1.text_input("Keterangan", placeholder="Contoh: Gaji, Makan siang, Bensin...")
    nominal = c2.number_input("Nominal (Rp)", min_value=0, step=1000)

    submit = st.form_submit_button("Simpan Laporan", use_container_width=True, type="primary")

    if submit:
        if not keterangan.strip() or nominal <= 0:
            st.error("Keterangan tidak boleh kosong dan nominal harus lebih dari 0!")
        else:
            st.session_state.transaksi.append({
                "Tanggal": tanggal.strftime("%d/%m/%Y"),
                "Jenis": jenis,
                "Keterangan": keterangan.strip(),
                "Nominal": nominal
            })
            simpan_data(st.session_state.transaksi)
            st.rerun()

# Tabel Riwayat Laporan
st.subheader("Daftar Laporan Transaksi")
if not st.session_state.transaksi:
    st.info("Belum ada catatan pemasukan atau pengeluaran.")
else:
    df = pd.DataFrame(st.session_state.transaksi)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if st.button("Hapus Semua Laporan", type="secondary"):
        st.session_state.transaksi = []
        simpan_data([])
        st.rerun()

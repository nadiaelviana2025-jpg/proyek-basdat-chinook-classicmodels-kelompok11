
"""Halaman Utama (Overview)."""
import streamlit as st

st.title("📈 Database Analytics Dashboard")
st.caption(
    "Analisis dan visualisasi data dari dua database relasional: "
    "Chinook dan Classicmodels"
)

# Identitas kelompok
st.subheader("👥 Pengembang")
anggota = [
    ["Nadia Elviana Putri", "25031030022"],
    ["Andaru Alya Pangestina", "25031030025"],
    ["Hesti Wiji Mulyani", "25031030057"],
    ["Arfel Alfranska", "25031030066"],
]

st.table(
    {
        "Nama Anggota": [a[0] for a in anggota],
        "NIM": [a[1] for a in anggota],
    }
)

st.divider()

# Informasi database
st.subheader("🗄️ Database yang Dianalisis")

c1, c2 = st.columns(2)

with c1:
    st.subheader("🎧 Chinook")
    st.write(
        "Database toko musik digital yang memuat informasi genre, "
        "artis, pelanggan, trek lagu, dan transaksi penjualan."
    )
    st.write("**Fokus analisis:**")
    st.markdown(
        """
        - Genre musik dengan pendapatan tertinggi.
        - Kontribusi penjualan antarnegara.
        - Popularitas artis berdasarkan volume penjualan trek.
        """
    )
    st.page_link(
        "pages/1_Chinook.py",
        label="Buka Dashboard Chinook →"
    )

with c2:
    st.subheader("🚘 Classicmodels")
    st.write(
        "Database perusahaan penjualan mobil klasik yang memuat "
        "informasi produk, pelanggan, pesanan, pembayaran, dan karyawan."
    )
    st.write("**Fokus analisis:**")
    st.markdown(
        """
        - Produk dengan penjualan tertinggi.
        - Kontribusi penjualan antarnegara.
        - Tren penjualan bulanan.
        """
    )
    st.page_link(
        "pages/2_Classicmodels.py",
        label="Buka Dashboard Classicmodels →"
    )

st.divider()

# Tujuan proyek
st.subheader("🎯 Tujuan Proyek")

st.markdown(
    """
    **A. Database Chinook**

    1. Mengidentifikasi genre musik paling laris berdasarkan total
       pendapatan penjualan.
    2. Memetakan kontribusi penjualan musik digital antarnegara guna
       mengidentifikasi pasar utama.
    3. Mengidentifikasi popularitas artis berdasarkan volume penjualan
       trek lagu.
    4. Membangun dashboard analitis interaktif berbasis SQL dan Streamlit
       untuk menyajikan informasi penjualan dan perilaku konsumen.

    **B. Database Classicmodels**

    1. Mengidentifikasi produk dengan penjualan terbanyak.
    2. Memetakan kontribusi penjualan antarnegara guna mengidentifikasi
       pasar utama.
    3. Mengevaluasi pergerakan pola penjualan bulanan guna
       mengidentifikasi periode penjualan tertinggi.
    4. Membangun dashboard analitis interaktif berbasis SQL dan Streamlit
       untuk menyajikan informasi performa produk, pasar utama,
       dan tren bulanan.
    """
)

st.divider()

st.caption(
    "Dikembangkan menggunakan MySQL, SQL, dan Streamlit."
)
"""Halaman Dashboard Chinook: 3 KPI + 3 grafik (Q1-Q6)."""
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

from db import read_query
from queries.chinook import (
    Q1_TOP_GENRE, Q2_TOP_NEGARA, Q3_TOP_ARTIS,
    Q4_TREN_BULANAN, Q5_TOP10_GENRE, Q6_TOP10_NEGARA,
    Q7_TABEL_ARTIS, Q8_TOTAL_TAHUN,
    Q_TAHUN, Q_NEGARA,
)

DB = "chinook"

st.title("🎧 Dashboard: Chinook (Toko Musik Digital)")
st.caption("Analisis penjualan musik berdasarkan genre, negara, dan artis.")

# ---------- Opsi filter (diambil dari database) ----------
try:
    opsi_tahun = read_query(DB, Q_TAHUN)["tahun"].astype(int).tolist()
    opsi_negara = read_query(DB, Q_NEGARA)["negara"].tolist()
except SQLAlchemyError as exc:
    st.error("Tidak dapat terhubung ke database Chinook. "
             "Periksa MySQL di XAMPP dan file .streamlit/secrets.toml.")
    with st.expander("Detail teknis"):
        st.code(f"{type(exc).__name__}: {exc}")
    st.stop()


def reset_filter():
    st.session_state["ch_tahun"] = "Semua"
    st.session_state["ch_negara"] = "Semua"


f1, f2, f3 = st.columns([2, 2, 1])
pilih_tahun = f1.selectbox("Tahun", ["Semua"] + opsi_tahun, key="ch_tahun")
pilih_negara = f2.selectbox("Negara", ["Semua"] + opsi_negara, key="ch_negara")
f3.write("")
f3.button("Reset Filter", on_click=reset_filter)

tahun = None if pilih_tahun == "Semua" else int(pilih_tahun)
negara = None if pilih_negara == "Semua" else pilih_negara

p_semua = {"tahun": tahun, "negara": negara}   # query yang memakai 2 filter
p_tahun = {"tahun": tahun}                     # query yang hanya memakai filter tahun

# ---------- KPI ----------
try:
    kpi_genre = read_query(DB, Q1_TOP_GENRE, p_semua)
    kpi_negara = read_query(DB, Q2_TOP_NEGARA, p_tahun)
    kpi_artis = read_query(DB, Q3_TOP_ARTIS, p_semua)
    tren = read_query(DB, Q4_TREN_BULANAN, p_semua)
    genre10 = read_query(DB, Q5_TOP10_GENRE, p_semua)
    negara10 = read_query(DB, Q6_TOP10_NEGARA, p_tahun)
    tabel_artis = read_query(DB, Q7_TABEL_ARTIS, p_semua)
    total_tahun = read_query(DB, Q8_TOTAL_TAHUN, p_tahun)
except SQLAlchemyError as exc:
    st.error("Terjadi kesalahan saat menjalankan query.")
    with st.expander("Detail teknis"):
        st.code(f"{type(exc).__name__}: {exc}")
    st.stop()

k1, k2, k3 = st.columns(3)
if kpi_genre.empty:
    k1.metric("Top Genre Terlaris", "-")
    k2.metric("Pasar Utama (Negara)", "-")
    k3.metric("Artis Terpopuler", "-")
else:
    k1.metric("Top Genre Terlaris", kpi_genre.loc[0, "genre"],
              f"${kpi_genre.loc[0, 'pendapatan']:,.2f}", delta_color="off")
    k2.metric("Pasar Utama (Negara)", kpi_negara.loc[0, "negara"],
              f"${kpi_negara.loc[0, 'total_penjualan']:,.2f}", delta_color="off")
    k3.metric("Artis Terpopuler", kpi_artis.loc[0, "artis"],
              f"{int(kpi_artis.loc[0, 'lagu_terjual'])} lagu terjual", delta_color="off")

st.caption("Pasar utama dan 10 negara teratas hanya dipengaruhi filter Tahun "
           "(mencari negara teratas tidak masuk akal bila negara sudah dipilih).")

if tren.empty:
    st.warning("Tidak ada transaksi untuk kombinasi filter ini. Coba ubah Tahun atau Negara.")
    st.stop()

# ---------- Grafik ----------
st.subheader("Tren Pendapatan Bulanan")
fig = px.line(tren, x="bulan", y="pendapatan", markers=True,
              labels={"bulan": "Bulan", "pendapatan": "Pendapatan (USD)"})
fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
st.plotly_chart(fig)

g1, g2 = st.columns(2)
with g1:
    st.subheader("10 Genre dengan Pendapatan Tertinggi")
    d = genre10.sort_values("pendapatan")
    fig = px.bar(d, x="pendapatan", y="genre", orientation="h", text_auto=".2f",
                 labels={"genre": "Genre", "pendapatan": "Pendapatan (USD)"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)
with g2:
    st.subheader("10 Negara dengan Penjualan Tertinggi")
    d = negara10.sort_values("total_penjualan")
    fig = px.bar(d, x="total_penjualan", y="negara", orientation="h", text_auto=".2f",
                 labels={"negara": "Negara", "total_penjualan": "Total Penjualan (USD)"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)

# ---------- Tabel hasil analisis + Insight ----------
# Angka untuk insight (semua berasal dari query, bukan angka manual)
total_filter = float(tren["pendapatan"].sum())                       # sesuai Tahun + Negara
total_semua_negara = float(total_tahun.loc[0, "total"] or 0)         # sesuai Tahun saja

genre_nama = kpi_genre.loc[0, "genre"]
genre_pend = float(kpi_genre.loc[0, "pendapatan"])
genre_pct = genre_pend / total_filter * 100 if total_filter else 0

negara_nama = kpi_negara.loc[0, "negara"]
negara_pend = float(kpi_negara.loc[0, "total_penjualan"])
negara_pct = negara_pend / total_semua_negara * 100 if total_semua_negara else 0

artis_nama = kpi_artis.loc[0, "artis"]
artis_lagu = int(kpi_artis.loc[0, "lagu_terjual"])
artis_pct = float(kpi_artis.loc[0, "pendapatan"]) / total_filter * 100 if total_filter else 0

bulan_puncak = tren.loc[tren["pendapatan"].idxmax()]

col_tabel, col_insight = st.columns([2, 1])

with col_tabel:
    with st.container(border=True):
        st.subheader("Tabel Hasil Analisis")
        st.caption("15 artis dengan pendapatan tertinggi (mengikuti filter Tahun dan Negara).")
        st.dataframe(
            tabel_artis,
            hide_index=True,
            column_config={
                "artis": "Artis",
                "jumlah_album": st.column_config.NumberColumn("Album Terjual", format="%d"),
                "lagu_terjual": st.column_config.NumberColumn("Lagu Terjual", format="%d"),
                "pendapatan": st.column_config.NumberColumn("Pendapatan (USD)", format="$%.2f"),
                "kontribusi_persen": st.column_config.NumberColumn("Kontribusi (%)", format="%.2f%%"),
            },
        )

with col_insight:
    with st.container(border=True):
        st.subheader("💡 Insight Utama")
        st.markdown(f"""
- **Genre unggulan: {genre_nama}.** Menyumbang **${genre_pend:,.2f}**
  (**{genre_pct:.1f}%** dari total pendapatan pada filter ini).
- **Pasar utama: {negara_nama}.** Menyumbang **${negara_pend:,.2f}**
  (**{negara_pct:.1f}%** dari total penjualan seluruh negara).
- **Artis terpopuler: {artis_nama}.** Terjual **{artis_lagu} lagu**
  dengan kontribusi **{artis_pct:.1f}%** dari total pendapatan.
- **Bulan penjualan tertinggi: {bulan_puncak['bulan']}**
  (${bulan_puncak['pendapatan']:,.2f}).
""")
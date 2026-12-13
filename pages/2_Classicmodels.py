"""Halaman Dashboard Classicmodels: 3 KPI, grafik, tabel, dan insight."""
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError

from db import read_query
from queries.classicmodels import (
    Q1_TOP_PRODUK, Q2_TOP_NEGARA, Q3_BULAN_PUNCAK,
    Q4_TREN_BULANAN, Q5_TOP10_PRODUK, Q6_TOP10_NEGARA,
    Q7_TABEL_PRODUK, Q_TOTAL_TAHUN,
    Q8_KATEGORI_TAHUN, Q9_PRODUK_NEGARA, Q10_TREN_KATEGORI,
    Q_TAHUN, Q_NEGARA, Q_KATEGORI,
)

DB = "classicmodels"

st.title("🚘 Dashboard: Classicmodels (Penjualan Model Mobil Klasik)")
st.caption("Analisis penjualan berdasarkan produk, negara pelanggan, dan kategori produk.")

# ---------- Opsi filter (diambil dari database) ----------
try:
    opsi_tahun = read_query(DB, Q_TAHUN)["tahun"].astype(int).tolist()
    opsi_negara = read_query(DB, Q_NEGARA)["negara"].tolist()
    opsi_kategori = read_query(DB, Q_KATEGORI)["kategori"].tolist()
except SQLAlchemyError as exc:
    st.error("Tidak dapat terhubung ke database Classicmodels. "
             "Periksa MySQL di XAMPP, nama database, dan file .streamlit/secrets.toml.")
    with st.expander("Detail teknis"):
        st.code(f"{type(exc).__name__}: {exc}")
    st.stop()


def reset_filter():
    st.session_state["cm_tahun"] = "Semua"
    st.session_state["cm_negara"] = "Semua"
    st.session_state["cm_kategori"] = "Semua"


f1, f2, f3, f4 = st.columns([2, 2, 2, 1])
pilih_tahun = f1.selectbox("Tahun", ["Semua"] + opsi_tahun, key="cm_tahun")
pilih_negara = f2.selectbox("Negara", ["Semua"] + opsi_negara, key="cm_negara")
pilih_kategori = f3.selectbox("Kategori Produk", ["Semua"] + opsi_kategori, key="cm_kategori")
f4.write("")
f4.button("Reset Filter", on_click=reset_filter)

tahun = None if pilih_tahun == "Semua" else int(pilih_tahun)
negara = None if pilih_negara == "Semua" else pilih_negara
kategori = None if pilih_kategori == "Semua" else pilih_kategori

p_semua = {"tahun": tahun, "negara": negara, "kategori": kategori}
p_tahun = {"tahun": tahun}
p_tahun_negara = {"tahun": tahun, "negara": negara}
p_tahun_kategori = {"tahun": tahun, "kategori": kategori}

# ---------- Ambil data ----------
try:
    produk = read_query(DB, Q1_TOP_PRODUK, p_semua)
    pasar = read_query(DB, Q2_TOP_NEGARA, p_tahun)
    bulan = read_query(DB, Q3_BULAN_PUNCAK, p_semua)
    tren = read_query(DB, Q4_TREN_BULANAN, p_semua)
    top_produk = read_query(DB, Q5_TOP10_PRODUK, p_semua)
    top_negara = read_query(DB, Q6_TOP10_NEGARA, p_tahun)
    tabel_produk = read_query(DB, Q7_TABEL_PRODUK, p_semua)
    total_tahun = read_query(DB, Q_TOTAL_TAHUN, p_tahun)
    kat_tahun = read_query(DB, Q8_KATEGORI_TAHUN, p_tahun)
    prod_negara = read_query(DB, Q9_PRODUK_NEGARA, p_tahun_negara)
    tren_kat = read_query(DB, Q10_TREN_KATEGORI, p_tahun_kategori)
except SQLAlchemyError as exc:
    st.error("Terjadi kesalahan saat menjalankan query.")
    with st.expander("Detail teknis"):
        st.code(f"{type(exc).__name__}: {exc}")
    st.stop()

# ---------- KPI ----------
if produk.empty or bulan.empty or pasar.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Coba ubah Tahun, Negara, atau Kategori.")
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("Produk Terlaris", produk.loc[0, "produk"],
          f"${produk.loc[0, 'pendapatan']:,.2f}", delta_color="off")
k2.metric("Pasar Utama (Negara)", pasar.loc[0, "negara"],
          f"${pasar.loc[0, 'total_penjualan']:,.2f}", delta_color="off")
k3.metric("Bulan Penjualan Tertinggi", bulan.loc[0, "bulan"],
          f"${bulan.loc[0, 'pendapatan']:,.2f}", delta_color="off")

st.caption("Pasar utama dan 10 negara teratas hanya dipengaruhi filter Tahun "
           "(mencari negara teratas tidak masuk akal bila negara sudah dipilih).")

# ---------- Grafik ----------
st.subheader("Tren Penjualan Bulanan")
fig = px.line(tren, x="bulan", y="pendapatan", markers=True,
              labels={"bulan": "Bulan", "pendapatan": "Penjualan (USD)"})
fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
st.plotly_chart(fig)

g1, g2 = st.columns(2)
with g1:
    st.subheader("10 Produk Terlaris")
    d = top_produk.sort_values("pendapatan")
    fig = px.bar(d, x="pendapatan", y="produk", color="kategori", orientation="h",
                 labels={"produk": "Produk", "pendapatan": "Penjualan (USD)",
                         "kategori": "Kategori"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)
with g2:
    st.subheader("Kontribusi Penjualan per Negara (%)")
    d = top_negara.sort_values("persen_kontribusi")
    fig = px.bar(d, x="persen_kontribusi", y="negara", orientation="h", text_auto=".2f",
                 labels={"negara": "Negara", "persen_kontribusi": "Kontribusi (%)"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)

# ---------- Analisis pendukung (mengikuti filter) ----------
st.subheader("Analisis Pendukung")
h1, h2 = st.columns(2)
with h1:
    st.markdown("**Kontribusi Kategori Produk** (mengikuti filter Tahun)")
    fig = px.bar(kat_tahun, x="kategori", y="pendapatan",
                 labels={"kategori": "Kategori", "pendapatan": "Penjualan (USD)"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)
with h2:
    st.markdown("**10 Produk Terlaris di Negara Terpilih** (mengikuti filter Tahun dan Negara)")
    d = prod_negara.sort_values("pendapatan")
    fig = px.bar(d, x="pendapatan", y="produk", orientation="h",
                 labels={"produk": "Produk", "pendapatan": "Penjualan (USD)"})
    fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
    st.plotly_chart(fig)

st.markdown("**Tren Bulanan per Kategori** (mengikuti filter Tahun dan Kategori)")
fig = px.line(tren_kat, x="bulan", y="pendapatan", color="kategori", markers=True,
              labels={"bulan": "Bulan", "pendapatan": "Penjualan (USD)", "kategori": "Kategori"})
fig.update_layout(margin=dict(l=5, r=5, t=10, b=5))
st.plotly_chart(fig)

# ---------- Tabel hasil analisis + Insight ----------
# Angka untuk insight (semua berasal dari query, bukan angka manual)
total_filter = float(tren["pendapatan"].sum())                       # sesuai Tahun + Negara + Kategori
total_semua_negara = float(total_tahun.loc[0, "total"] or 0)         # sesuai Tahun saja

produk_nama = produk.loc[0, "produk"]
produk_kat = produk.loc[0, "kategori"]
produk_pend = float(produk.loc[0, "pendapatan"])
produk_pct = produk_pend / total_filter * 100 if total_filter else 0

pasar_nama = pasar.loc[0, "negara"]
pasar_pend = float(pasar.loc[0, "total_penjualan"])
pasar_pct = pasar_pend / total_semua_negara * 100 if total_semua_negara else 0

bulan_nama = bulan.loc[0, "bulan"]
bulan_pend = float(bulan.loc[0, "pendapatan"])

kat_nama = kat_tahun.loc[0, "kategori"]
kat_total = float(kat_tahun["pendapatan"].sum())
kat_pct = float(kat_tahun.loc[0, "pendapatan"]) / kat_total * 100 if kat_total else 0

col_tabel, col_insight = st.columns([2, 1])

with col_tabel:
    with st.container(border=True):
        st.subheader("Tabel Hasil Analisis")
        st.caption("15 produk dengan pendapatan tertinggi (mengikuti filter Tahun, Negara, dan Kategori).")
        st.dataframe(
            tabel_produk,
            hide_index=True,
            column_config={
                "produk": "Produk",
                "kategori": "Kategori",
                "jumlah_pesanan": st.column_config.NumberColumn("Jumlah Pesanan", format="%d"),
                "unit_terjual": st.column_config.NumberColumn("Unit Terjual", format="%d"),
                "pendapatan": st.column_config.NumberColumn("Pendapatan (USD)", format="$%.2f"),
                "kontribusi_persen": st.column_config.NumberColumn("Kontribusi (%)", format="%.2f%%"),
            },
        )

with col_insight:
    with st.container(border=True):
        st.subheader("💡 Insight Utama")
        st.markdown(f"""
- **Produk unggulan: {produk_nama}** (kategori {produk_kat}). Menyumbang **${produk_pend:,.2f}**
  (**{produk_pct:.1f}%** dari total penjualan pada filter ini).
- **Pasar utama: {pasar_nama}.** Menyumbang **${pasar_pend:,.2f}**
  (**{pasar_pct:.1f}%** dari total penjualan seluruh negara).
- **Bulan penjualan tertinggi: {bulan_nama}**
  (${bulan_pend:,.2f}).
- **Kategori terbesar: {kat_nama}.** Menyumbang **{kat_pct:.1f}%** dari penjualan
  pada tahun yang dipilih.
""")
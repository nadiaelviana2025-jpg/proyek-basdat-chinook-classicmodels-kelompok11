"""Koneksi database (SQLAlchemy) untuk dua database: chinook dan classicmodels.

Kredensial dibaca dari .streamlit/secrets.toml (tidak ditulis di kode).
"""
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


@st.cache_resource
def get_engine(db_key: str):
    """Buat engine untuk database tertentu. db_key: 'chinook' atau 'classicmodels'."""
    cfg = st.secrets["mysql"]
    nama_db = st.secrets["databases"][db_key]
    url = URL.create(
        drivername="mysql+pymysql",
        username=cfg["user"],
        password=cfg.get("password", ""),
        host=cfg.get("host", "localhost"),
        port=int(cfg.get("port", 3306)),
        database=nama_db,
    )
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800)


@st.cache_data(ttl=600, show_spinner="Memuat data...")
def read_query(db_key: str, query: str, params: dict | None = None) -> pd.DataFrame:
    """Jalankan query SQL dan kembalikan DataFrame.

    params diisi ke placeholder :nama di dalam query (aman dari SQL injection).
    """
    with get_engine(db_key).connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params or {})

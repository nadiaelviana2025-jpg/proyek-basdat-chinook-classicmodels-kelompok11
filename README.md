# Database Analytics Dashboard (Chinook dan Classicmodels)

Aplikasi dashboard analitik interaktif berbasis **Python + Streamlit** yang membaca data langsung dari dua database relasional (MySQL/MariaDB) melalui query SQL.

- **Chinook**: toko musik digital (genre, artis, negara, tren pendapatan).
- **Classicmodels**: penjualan model kendaraan klasik (produk, negara, bulan, kategori).

**Kelompok:** Kelompok 11
**Anggota:** Nadia Elviana Putri (25031030022), Andaru Alya Pangestina (25031030025), Hesti Wiji Mulyani (25031030057), dan Arfel Alfranska (25031030066)

**Mata kuliah:** Basis Data, Universitas Negeri Yogyakarta, 2026/2027

## Isi aplikasi

| Halaman | Isi |
|---|---|
| Overview | Judul proyek, identitas pengembang, deskripsi kedua database, navigasi |
| Chinook | 3 KPI, 3 grafik, 2 filter (Tahun, Negara), tabel hasil analisis, insight |
| Classicmodels | 3 KPI, grafik, 3 filter (Tahun, Negara, Kategori Produk), tabel hasil analisis, insight |

## Struktur folder

```
source_code/
├── app.py                  # titik masuk aplikasi (navigasi antarhalaman)
├── overview.py             # halaman Overview
├── db.py                   # koneksi database (SQLAlchemy) untuk dua database
├── pages/
│   ├── 1_Chinook.py        # dashboard Chinook
│   └── 2_Classicmodels.py  # dashboard Classicmodels
├── queries/
│   ├── chinook.py          # query SQL Chinook
│   └── classicmodels.py    # query SQL Classicmodels
├── .streamlit/
│   └── secrets.toml.example  # contoh konfigurasi koneksi (salin menjadi secrets.toml)
├── requirements.txt
└── README.md
```

Seluruh query SQL yang dipakai aplikasi tersimpan di folder `queries/`. File konfigurasi contoh memakai `secrets.toml.example` (format bawaan Streamlit), sebagai pengganti `.env.example`.

## Prasyarat

- Python 3.10 atau lebih baru
- MySQL/MariaDB (pengembangan memakai MariaDB 10.4.32 pada XAMPP) dan phpMyAdmin
- Database **chinook** dan **classicmodels** sudah diimpor (lihat `database/petunjuk_import_database.md`)

## Cara instalasi dan menjalankan

Perintah di bawah untuk Windows (PowerShell). Jalankan dari folder `source_code`.

1. **Siapkan database.** Nyalakan MySQL (XAMPP), lalu impor kedua database mengikuti `database/petunjuk_import_database.md`.

2. **Buat user MySQL khusus baca (disarankan).** Aplikasi hanya membaca data, jadi sebaiknya tidak memakai akun `root`. Jalankan di tab SQL phpMyAdmin:

   ```sql
   create user 'dashboard_reader'@'localhost' identified by 'ganti_dengan_sandi_kuat';
   grant select on chinook.* to 'dashboard_reader'@'localhost';
   grant select on classicmodels.* to 'dashboard_reader'@'localhost';
   flush privileges;
   ```

   Untuk uji coba cepat di XAMPP, akun `root` dengan password kosong juga bisa dipakai.

3. **Buat file konfigurasi.** Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu sesuaikan isinya (user, password, nama database). Untuk XAMPP dengan user `root` tanpa password, kosongkan nilai `password`. Jangan membagikan file `secrets.toml`.

   ```toml
   [mysql]
   user = "dashboard_reader"
   password = "ganti_dengan_sandi_kuat"
   host = "localhost"
   port = 3306

   [databases]
   chinook = "chinook"
   classicmodels = "classicmodels"
   ```

4. **Buat dan aktifkan virtual environment.**

   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

   Jika muncul pesan *running scripts is disabled*, jalankan sekali: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

5. **Pasang library.**

   ```powershell
   pip install -r requirements.txt
   ```

6. **Jalankan aplikasi.**

   ```powershell
   python -m streamlit run app.py
   ```

   Browser akan terbuka otomatis di `http://localhost:8501`. Aplikasi dijalankan melalui `app.py`, sedangkan `overview.py` adalah halaman utamanya.

## Versi yang digunakan

Rentang versi library dicantumkan di `requirements.txt`. Pengembangan dilakukan dengan versi berikut.

| Komponen | Versi |
|---|---|
| Python | 3.13 |
| Streamlit | 1.67.0 |
| MariaDB (XAMPP) | 10.4.32 |
| phpMyAdmin | 5.2.1 |

Versi library lain dapat dicek dengan `pip freeze` di folder proyek.

## Pemecahan masalah

| Gejala | Penyebab umum | Solusi |
|---|---|---|
| Pesan merah "Tidak dapat terhubung ke database" | MySQL belum menyala, atau `secrets.toml` salah | Start MySQL di XAMPP; cek user, password, dan nama database di `secrets.toml` |
| `streamlit` tidak dikenali | Library belum terpasang atau venv belum aktif | Aktifkan venv lalu `pip install -r requirements.txt`; jalankan dengan `python -m streamlit run app.py` |
| Query gagal dengan error tabel tidak ditemukan | Nama tabel tidak sama (huruf besar/kecil) | Lihat catatan nama tabel di `database/petunjuk_import_database.md` |
| `No module named 'queries'` atau `'db'` | Perintah dijalankan dari folder yang salah | Jalankan dari folder yang langsung berisi `app.py` |

## Catatan keamanan

Password dan kredensial tidak ditulis di kode. Koneksi membaca konfigurasi dari `.streamlit/secrets.toml`, yang tidak ikut dikumpulkan; hanya `secrets.toml.example` yang disertakan. Jangan meng-commit atau membagikan `secrets.toml`.

Aplikasi tidak mengemas data kedua database dan tidak dapat berjalan tanpa koneksi ke server MySQL/MariaDB yang berisi database `chinook` dan `classicmodels`.

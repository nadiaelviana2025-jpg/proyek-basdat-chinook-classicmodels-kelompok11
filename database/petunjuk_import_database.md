# Petunjuk Import Database

Aplikasi memakai dua database: **Chinook** dan **Classicmodels**. Dokumen ini menjelaskan sumber, versi, dan cara mengimpornya.

## 1. Sumber dan versi

| Database | Sumber | Berkas SQL | Jumlah tabel |
|---|---|---|---|
| Chinook | https://github.com/lerocha/chinook-database (folder `ChinookDatabase/DataSources`). Data yang dipakai merupakan **versi yang telah dimodifikasi** dengan periode transaksi 1 Januari 2021 sampai 22 Desember 2025 dan 412 faktur, sehingga tidak identik dengan sumber asli | `Chinook_MySql.sql` | 11 |
| Classicmodels | MySQL Tutorial (mysqltutorial.org), halaman *MySQL Sample Database* | `mysqlsampledatabase.sql` (di dalam berkas zip unduhan) | 8 |

Lingkungan pengembangan: MariaDB 10.4.32 (XAMPP) dan phpMyAdmin 5.2.1. Cek versi server dengan `select version();`.

Kedua berkas SQL sudah berisi perintah pembuatan database dan data, sehingga tidak perlu membuat database kosong terlebih dahulu.

## 2. Impor melalui phpMyAdmin (XAMPP)

1. Jalankan **Apache** dan **MySQL** di XAMPP Control Panel, lalu buka `http://localhost/phpmyadmin`.
2. Klik tab **Import** pada halaman utama (jangan memilih database tertentu dulu).
3. Klik **Choose File**, pilih berkas SQL Chinook, lalu klik **Import** di bagian bawah. Tunggu sampai muncul pesan berhasil.
4. Ulangi untuk Classicmodels (`mysqlsampledatabase.sql`, ekstrak dulu dari zip).
5. Muat ulang phpMyAdmin. Di panel kiri harus muncul database **chinook** dan **classicmodels**.

Jika impor gagal karena ukuran berkas atau waktu eksekusi, naikkan `upload_max_filesize`, `post_max_size`, dan `max_execution_time` di `php.ini` (XAMPP), lalu restart Apache. Alternatif lewat terminal:

```
mysql -u root -p < Chinook_MySql.sql
mysql -u root -p < mysqlsampledatabase.sql
```

## 3. Verifikasi hasil impor

Jalankan di tab SQL phpMyAdmin.

**Chinook** (harus ada 11 tabel):

```sql
use chinook;
show tables;
select round(sum(total), 2) from invoice;
select round(sum(unitprice * quantity), 2) from invoiceline;
```

Kedua angka total harus sama.

**Classicmodels** (harus ada 8 tabel):

```sql
use classicmodels;
show tables;
select round(sum(quantityordered * priceeach), 2) from orderdetails;
```

Nilai acuan dari data yang digunakan proyek ini:

| Pemeriksaan | Nilai acuan |
|---|---|
| Jumlah faktur Chinook | 412 |
| Total `invoice.total` Chinook (semua tahun) | 2328.60 |
| Total `orderdetails` Classicmodels (semua tahun) | 9604190.61 |

Jika angka hasil impor berbeda, periksa kembali berkas SQL yang diimpor, karena rentang tahun dan isi data bisa berbeda antarversi berkas.

## 4. Catatan nama tabel (huruf besar dan kecil)

Seluruh query aplikasi memakai nama tabel **huruf kecil** (misalnya `invoiceline`, `orderdetails`).

- Pada **Windows** (XAMPP), MariaDB/MySQL menyimpan nama tabel dalam huruf kecil secara bawaan, sehingga query langsung cocok.
- Pada **Linux**, nama tabel peka huruf besar-kecil. Berkas Chinook membuat tabel dengan huruf awal besar (`Album`, `Invoice`, dst.), sehingga query bisa gagal. Solusinya, tambahkan `lower_case_table_names=1` pada bagian `[mysqld]` di berkas konfigurasi server **sebelum** mengimpor database.

## 5. Menyambungkan ke aplikasi

Nama database pada `.streamlit/secrets.toml` harus sama dengan nama di phpMyAdmin:

```toml
[databases]
chinook = "chinook"
classicmodels = "classicmodels"
```

Langkah menjalankan aplikasi ada di `source_code/README.md`.

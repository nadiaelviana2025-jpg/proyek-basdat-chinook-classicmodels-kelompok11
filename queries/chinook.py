"""Query SQL database Chinook (nama tabel huruf kecil).

Placeholder :tahun dan :negara diisi dari Python.
Nilai None berarti "Semua" (tidak difilter).
"""

# ---------------------------------------------------------------
# KPI
# ---------------------------------------------------------------

# Q1. Top genre terlaris (JOIN 4 tabel, SUM, GROUP BY, ORDER BY, WHERE)
Q1_TOP_GENRE = """
select g.name as genre,
       round(sum(il.unitprice * il.quantity), 2) as pendapatan
from invoiceline il
join invoice i on il.invoiceid = i.invoiceid
join track   t on il.trackid   = t.trackid
join genre   g on t.genreid    = g.genreid
where (:tahun  is null or year(i.invoicedate) = :tahun)
  and (:negara is null or i.billingcountry    = :negara)
group by g.genreid, g.name
order by pendapatan desc
limit 1
"""

# Q2. Pasar utama (negara). Tidak memakai filter negara.
Q2_TOP_NEGARA = """
select i.billingcountry as negara,
       round(sum(i.total), 2) as total_penjualan
from invoice i
where (:tahun is null or year(i.invoicedate) = :tahun)
group by i.billingcountry
order by total_penjualan desc
limit 1
"""

# Q3. Artis terpopuler = lagu terjual terbanyak (JOIN 5 tabel)
Q3_TOP_ARTIS = """
select ar.name as artis,
       sum(il.quantity) as lagu_terjual,
       round(sum(il.unitprice * il.quantity), 2) as pendapatan
from invoiceline il
join invoice i  on il.invoiceid = i.invoiceid
join track   t  on il.trackid   = t.trackid
join album   al on t.albumid    = al.albumid
join artist  ar on al.artistid  = ar.artistid
where (:tahun  is null or year(i.invoicedate) = :tahun)
  and (:negara is null or i.billingcountry    = :negara)
group by ar.artistid, ar.name
order by lagu_terjual desc, pendapatan desc
limit 1
"""

# ---------------------------------------------------------------
# GRAFIK
# ---------------------------------------------------------------

# Q4. Tren pendapatan bulanan (line chart)
Q4_TREN_BULANAN = """
select date_format(i.invoicedate, '%Y-%m') as bulan,
       round(sum(i.total), 2) as pendapatan,
       count(i.invoiceid)     as jumlah_transaksi
from invoice i
where (:tahun  is null or year(i.invoicedate) = :tahun)
  and (:negara is null or i.billingcountry    = :negara)
group by date_format(i.invoicedate, '%Y-%m')
order by bulan
"""

# Q5. 10 genre dengan pendapatan tertinggi (bar chart, memakai HAVING)
Q5_TOP10_GENRE = """
select g.name as genre,
       round(sum(il.unitprice * il.quantity), 2) as pendapatan,
       sum(il.quantity) as lagu_terjual
from invoiceline il
join invoice i on il.invoiceid = i.invoiceid
join track   t on il.trackid   = t.trackid
join genre   g on t.genreid    = g.genreid
where (:tahun  is null or year(i.invoicedate) = :tahun)
  and (:negara is null or i.billingcountry    = :negara)
group by g.genreid, g.name
having sum(il.quantity) > 0
order by pendapatan desc
limit 10
"""

# Q6. 10 negara dengan penjualan tertinggi (bar chart). Tidak memakai filter negara.
Q6_TOP10_NEGARA = """
select i.billingcountry as negara,
       round(sum(i.total), 2) as total_penjualan,
       count(distinct i.customerid) as jumlah_pelanggan,
       round(avg(i.total), 2) as rata_rata_transaksi
from invoice i
where (:tahun is null or year(i.invoicedate) = :tahun)
group by i.billingcountry
order by total_penjualan desc
limit 10
"""

# ---------------------------------------------------------------
# TABEL & INSIGHT
# ---------------------------------------------------------------

# Q7. Tabel analisis: 15 artis dengan pendapatan tertinggi + kontribusi % (window function)
Q7_TABEL_ARTIS = """
select ar.name as artis,
       count(distinct al.albumid) as jumlah_album,
       sum(il.quantity) as lagu_terjual,
       round(sum(il.unitprice * il.quantity), 2) as pendapatan,
       round(100 * sum(il.unitprice * il.quantity)
                 / sum(sum(il.unitprice * il.quantity)) over (), 2) as kontribusi_persen
from invoiceline il
join invoice i  on il.invoiceid = i.invoiceid
join track   t  on il.trackid   = t.trackid
join album   al on t.albumid    = al.albumid
join artist  ar on al.artistid  = ar.artistid
where (:tahun  is null or year(i.invoicedate) = :tahun)
  and (:negara is null or i.billingcountry    = :negara)
group by ar.artistid, ar.name
order by pendapatan desc, ar.name
limit 15
"""

# Q8. Total penjualan semua negara (penyebut persen pasar utama). Tidak memakai filter negara.
Q8_TOTAL_TAHUN = """
select round(sum(total), 2) as total
from invoice
where (:tahun is null or year(invoicedate) = :tahun)
"""

# ---------------------------------------------------------------
# FILTER (dropdown Tahun dan Negara)
# ---------------------------------------------------------------
Q_TAHUN = """
select distinct year(invoicedate) as tahun
from invoice
order by tahun
"""

Q_NEGARA = """
select distinct billingcountry as negara
from invoice
order by negara
"""

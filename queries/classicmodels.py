"""Query SQL database Classicmodels (nama tabel huruf kecil).

Placeholder :tahun, :negara, dan :kategori diisi dari Python.
Nilai None berarti "Semua" (tidak difilter).
Penjualan = quantityordered * priceeach (tabel orderdetails).
Negara = negara pelanggan (customers.country).
"""

# ---------------------------------------------------------------
# KPI
# ---------------------------------------------------------------

# Q1. Produk terlaris (JOIN 4 tabel, SUM, GROUP BY, ORDER BY, WHERE)
Q1_TOP_PRODUK = """
select p.productname as produk,
       p.productline as kategori,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from orderdetails od
join orders    o on od.ordernumber  = o.ordernumber
join customers c on o.customernumber = c.customernumber
join products  p on od.productcode  = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:negara   is null or c.country         = :negara)
  and (:kategori is null or p.productline     = :kategori)
group by p.productcode, p.productname, p.productline
order by pendapatan desc
limit 1
"""

# Q2. Pasar utama (negara). Tidak memakai filter negara dan kategori.
Q2_TOP_NEGARA = """
select c.country as negara,
       round(sum(od.quantityordered * od.priceeach), 2) as total_penjualan
from customers c
join orders       o  on c.customernumber = o.customernumber
join orderdetails od on o.ordernumber    = od.ordernumber
where (:tahun is null or year(o.orderdate) = :tahun)
group by c.country
order by total_penjualan desc
limit 1
"""

# Q3. Bulan dengan penjualan tertinggi
Q3_BULAN_PUNCAK = """
select date_format(o.orderdate, '%Y-%m') as bulan,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from orders o
join customers    c  on o.customernumber = c.customernumber
join orderdetails od on o.ordernumber    = od.ordernumber
join products     p  on od.productcode   = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:negara   is null or c.country         = :negara)
  and (:kategori is null or p.productline     = :kategori)
group by date_format(o.orderdate, '%Y-%m')
order by pendapatan desc, bulan
limit 1
"""

# ---------------------------------------------------------------
# GRAFIK
# ---------------------------------------------------------------

# Q4. Tren penjualan bulanan (line chart)
Q4_TREN_BULANAN = """
select date_format(o.orderdate, '%Y-%m') as bulan,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from orders o
join customers    c  on o.customernumber = c.customernumber
join orderdetails od on o.ordernumber    = od.ordernumber
join products     p  on od.productcode   = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:negara   is null or c.country         = :negara)
  and (:kategori is null or p.productline     = :kategori)
group by date_format(o.orderdate, '%Y-%m')
order by bulan
"""

# Q5. 10 produk dengan pendapatan tertinggi (bar chart horizontal)
Q5_TOP10_PRODUK = """
select p.productname as produk,
       p.productline as kategori,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from orderdetails od
join orders    o on od.ordernumber  = o.ordernumber
join customers c on o.customernumber = c.customernumber
join products  p on od.productcode  = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:negara   is null or c.country         = :negara)
  and (:kategori is null or p.productline     = :kategori)
group by p.productcode, p.productname, p.productline
order by pendapatan desc
limit 10
"""

# Q6. 10 negara dengan kontribusi penjualan tertinggi (window function). Tidak memakai filter negara dan kategori.
Q6_TOP10_NEGARA = """
select c.country as negara,
       round(sum(od.quantityordered * od.priceeach), 2) as total_penjualan,
       round(100 * sum(od.quantityordered * od.priceeach)
                 / sum(sum(od.quantityordered * od.priceeach)) over (), 2) as persen_kontribusi
from customers c
join orders       o  on c.customernumber = o.customernumber
join orderdetails od on o.ordernumber    = od.ordernumber
where (:tahun is null or year(o.orderdate) = :tahun)
group by c.country
order by total_penjualan desc
limit 10
"""

# ---------------------------------------------------------------
# TABEL & INSIGHT
# ---------------------------------------------------------------

# Q7. Tabel analisis: 15 produk dengan pendapatan tertinggi + kontribusi % (window function)
Q7_TABEL_PRODUK = """
select p.productname as produk,
       p.productline as kategori,
       count(distinct o.ordernumber) as jumlah_pesanan,
       sum(od.quantityordered) as unit_terjual,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan,
       round(100 * sum(od.quantityordered * od.priceeach)
                 / sum(sum(od.quantityordered * od.priceeach)) over (), 2) as kontribusi_persen
from orderdetails od
join orders    o on od.ordernumber  = o.ordernumber
join customers c on o.customernumber = c.customernumber
join products  p on od.productcode  = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:negara   is null or c.country         = :negara)
  and (:kategori is null or p.productline     = :kategori)
group by p.productcode, p.productname, p.productline
order by pendapatan desc, p.productname
limit 15
"""

# Q_TOTAL_TAHUN. Total penjualan semua negara (penyebut persen pasar utama). Tidak memakai filter negara dan kategori.
Q_TOTAL_TAHUN = """
select round(sum(od.quantityordered * od.priceeach), 2) as total
from orderdetails od
join orders o on od.ordernumber = o.ordernumber
where (:tahun is null or year(o.orderdate) = :tahun)
"""

# ---------------------------------------------------------------
# PENDUKUNG (hasil mengikuti filter)
# ---------------------------------------------------------------

# Q8. Kontribusi kategori produk (filter tahun)
Q8_KATEGORI_TAHUN = """
select p.productline as kategori,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from products p
join orderdetails od on p.productcode = od.productcode
join orders       o  on od.ordernumber = o.ordernumber
where (:tahun is null or year(o.orderdate) = :tahun)
group by p.productline
order by pendapatan desc
"""

# Q9. 10 produk terlaris pada negara terpilih (filter tahun dan negara)
Q9_PRODUK_NEGARA = """
select p.productname as produk,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from customers c
join orders       o  on c.customernumber = o.customernumber
join orderdetails od on o.ordernumber    = od.ordernumber
join products     p  on od.productcode   = p.productcode
where (:tahun  is null or year(o.orderdate) = :tahun)
  and (:negara is null or c.country         = :negara)
group by p.productcode, p.productname
order by pendapatan desc
limit 10
"""

# Q10. Tren penjualan bulanan per kategori (filter tahun dan kategori)
Q10_TREN_KATEGORI = """
select date_format(o.orderdate, '%Y-%m') as bulan,
       p.productline as kategori,
       round(sum(od.quantityordered * od.priceeach), 2) as pendapatan
from orders o
join orderdetails od on o.ordernumber  = od.ordernumber
join products     p  on od.productcode = p.productcode
where (:tahun    is null or year(o.orderdate) = :tahun)
  and (:kategori is null or p.productline     = :kategori)
group by date_format(o.orderdate, '%Y-%m'), p.productline
order by bulan, kategori
"""

# ---------------------------------------------------------------
# FILTER (dropdown Tahun, Negara, dan Kategori produk)
# ---------------------------------------------------------------
Q_TAHUN = """
select distinct year(orderdate) as tahun
from orders
order by tahun
"""

Q_NEGARA = """
select distinct country as negara
from customers
order by negara
"""

Q_KATEGORI = """
select distinct productline as kategori
from productlines
order by kategori
"""
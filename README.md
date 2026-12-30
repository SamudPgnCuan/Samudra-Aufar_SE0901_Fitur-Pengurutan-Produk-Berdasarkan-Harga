# Fitur Pengurutan Produk Berdasarkan Harga

Tugas besar mata kuliah Analisis Kompleksitas Algoritma (SE0901) — Samudra Aufar.

Fitur internal marketplace untuk mengurutkan produk dari harga termurah (kolom `discounted_price`)
pada [Amazon Sales Dataset](https://www.kaggle.com/datasets/karkavelrajaj/amazon-sales-dataset)
(1465 produk). Pengguna dapat memilih salah satu dari dua algoritma yang diimplementasikan manual
(tanpa `sorted()` / `list.sort()`), dan kinerja keduanya dapat dibandingkan lewat benchmark.

## Struktur

| File | Fungsi |
|---|---|
| `src/sorting.py` | Modul bersama: loader dataset, `SortStrategy` (Strategy Pattern), `IterativeInsertionSortStrategy`, `RecursiveMergeSortStrategy`, `ProductCatalogSorter` (context) |
| `src/cheapest.py` | Jalankan kedua algoritma pada seluruh dataset, tampilkan waktu eksekusi + jumlah perbandingan masing-masing, lalu N produk termurah |
| `src/benchmark.py` | Bandingkan kedua algoritma pada ukuran data pilihan pengguna × 4 skenario; hasil berupa tabel dan grafik |
| `src/main.py` | Menu yang memanggil kedua fitur di atas |
| `src/amazon.csv` | Dataset |
| `results/` | Tabel hasil benchmark (`benchmark_results.csv`, `benchmark_table.md`) |
| `screenshots/` | Grafik hasil benchmark |

## Cara menjalankan

```bash
pip install -r requirements.txt

python src/cheapest.py        # fitur produk termurah (kedua algoritma langsung dijalankan dan dibandingkan)
python src/benchmark.py       # benchmark; program menanyakan jumlah data set dan ukuran tiap data set
python src/benchmark.py --sizes 100,154,300,600,900,1465   # tanpa input interaktif
python src/benchmark.py --show            # tampilkan juga jendela grafik
python src/main.py            # menu gabungan
```

`cheapest.py` tidak membutuhkan matplotlib; hanya `benchmark.py` yang memakainya.

## Metodologi benchmark

- **Ukuran data:** pengguna memilih sendiri berapa banyak data set (1–20) dan ukuran tiap data set
  (1 sampai 1465, tidak boleh ada ukuran yang sama), misalnya 5 data set: 100, 154, dst.
  Data diambil secara acak tanpa duplikat. Requirement tugas meminta minimal 6 ukuran data;
  program memberi catatan bila kurang. Ukuran yang sangat kecil membuat waktu eksekusi sangat
  singkat dan bervariasi, sehingga bandingkan terutama lewat jumlah perbandingan.
- **Skenario (4):**
  - *Already sorted* — data sudah terurut penuh (best case insertion sort: n−1 perbandingan).
  - *Nearly sorted* — 99% data sudah terurut, 1% data baru (minimal 1 item) ditambahkan di akhir
    (pembaruan inkremental pada katalog yang sudah terurut).
  - *Random* — urutan acak (average case).
  - *Reverse sorted* — urut menurun (worst case insertion sort).
- **Pengukuran:** waktu adalah rata-rata 10 kali jalan, garbage collector dimatikan
  selama pengukuran, `random.seed(42)` agar bisa direproduksi. Jumlah perbandingan bersifat deterministik.
- **Validasi:** setiap hasil pengurutan diperiksa terurut sebelum dicatat.

## Hasil contoh (6 ukuran data, n = 100 s.d. 1465)

![Grafik benchmark](screenshots/benchmark_sorting.png)

Waktu bergantung pada mesin; jumlah perbandingan tidak.

### Already Sorted (Best Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.008 | 0.068 | 0.12x | 99 | 316 |
| 373 | 0.032 | 0.306 | 0.10x | 372 | 1,529 |
| 646 | 0.058 | 0.553 | 0.10x | 645 | 2,899 |
| 919 | 0.082 | 0.849 | 0.10x | 918 | 4,405 |
| 1,192 | 0.104 | 1.107 | 0.09x | 1,191 | 5,876 |
| 1,465 | 0.130 | 1.382 | 0.09x | 1,464 | 7,434 |

### Nearly Sorted (99% terurut + 1% data baru)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.011 | 0.071 | 0.16x | 163 | 322 |
| 373 | 0.076 | 0.300 | 0.25x | 1,037 | 1,550 |
| 646 | 0.182 | 0.556 | 0.33x | 2,403 | 2,930 |
| 919 | 0.362 | 0.859 | 0.42x | 4,668 | 4,461 |
| 1,192 | 0.679 | 1.106 | 0.61x | 9,343 | 5,958 |
| 1,465 | 1.001 | 1.395 | 0.72x | 13,748 | 7,534 |

### Random (Average Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.137 | 0.086 | 1.58x | 2,353 | 552 |
| 373 | 2.151 | 0.396 | 5.44x | 34,485 | 2,741 |
| 646 | 7.107 | 0.766 | 9.28x | 104,439 | 5,232 |
| 919 | 14.013 | 1.138 | 12.31x | 199,205 | 7,906 |
| 1,192 | 25.590 | 1.551 | 16.50x | 354,313 | 10,733 |
| 1,465 | 39.691 | 1.950 | 20.35x | 553,273 | 13,560 |

### Reverse Sorted (Worst Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.279 | 0.073 | 3.83x | 4,935 | 365 |
| 373 | 4.386 | 0.323 | 13.59x | 69,063 | 1,758 |
| 646 | 13.758 | 0.609 | 22.58x | 206,960 | 3,351 |
| 919 | 29.109 | 0.910 | 31.99x | 419,281 | 4,992 |
| 1,192 | 47.177 | 1.176 | 40.11x | 705,381 | 6,734 |
| 1,465 | 72.525 | 1.491 | 48.65x | 1,065,070 | 8,566 |

## Ringkasan temuan

- Jumlah perbandingan insertion sort sesuai teori: n−1 pada data terurut (1.464 untuk n=1465),
  ≈ n²/4 pada random, ≈ n(n−1)/2 pada reverse (1.065.070), sedangkan merge sort ≈ n·log₂n.
- **Already sorted** dan **nearly sorted (1% data baru)**: insertion sort lebih cepat daripada merge sort
  di semua ukuran yang diuji (≈ 10× lebih cepat pada data terurut; pada n=1465 nearly sorted 1,0 ms vs 1,4 ms).
  Secara jumlah perbandingan, merge sort baru lebih sedikit mulai n ≈ 900 pada nearly sorted, tetapi waktunya
  tetap lebih lambat karena overhead rekursi dan pembuatan list baru.
- **Random** dan **reverse**: merge sort jauh lebih unggul (≈ 20× dan ≈ 49× lebih cepat pada n=1465).
- Insertion sort in-place (memori O(1)); merge sort memakai memori tambahan O(n) karena slicing/merge.

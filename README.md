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
| `src/benchmark.py` | Bandingkan kedua algoritma pada ukuran data pilihan pengguna × 3 skenario; hasil berupa tabel dan grafik |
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
- **Skenario:**
  - *Nearly sorted* — 95% data sudah terurut, 5% data baru ditambahkan di akhir (pembaruan inkremental).
    Ini bukan best case murni (data terurut penuh, n−1 perbandingan), melainkan kasus mendekati terurut.
  - *Random* — urutan acak (average case).
  - *Reverse sorted* — urut menurun (worst case insertion sort).
- **Pengukuran:** waktu adalah rata-rata 10 kali jalan, garbage collector dimatikan
  selama pengukuran, `random.seed(42)` agar bisa direproduksi. Jumlah perbandingan bersifat deterministik.
- **Validasi:** setiap hasil pengurutan diperiksa terurut sebelum dicatat.

## Hasil contoh (6 ukuran data, n = 100 s.d. 1465)

![Grafik benchmark](screenshots/benchmark_sorting.png)

Waktu bergantung pada mesin; jumlah perbandingan tidak.

### Nearly Sorted (95% terurut + 5% data baru)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.029 | 0.092 | 0.31x | 347 | 337 |
| 373 | 0.348 | 0.394 | 0.88x | 3,996 | 1,614 |
| 646 | 0.921 | 0.748 | 1.23x | 9,952 | 3,052 |
| 919 | 1.932 | 1.108 | 1.74x | 20,150 | 4,640 |
| 1,192 | 4.119 | 1.449 | 2.84x | 38,074 | 6,196 |
| 1,465 | 5.311 | 1.785 | 2.98x | 59,413 | 7,843 |

### Random (Average Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.176 | 0.109 | 1.61x | 2,353 | 552 |
| 373 | 2.769 | 0.501 | 5.52x | 34,485 | 2,741 |
| 646 | 9.109 | 1.005 | 9.06x | 104,439 | 5,232 |
| 919 | 18.644 | 2.133 | 8.74x | 199,205 | 7,906 |
| 1,192 | 30.939 | 2.045 | 15.13x | 354,313 | 10,733 |
| 1,465 | 52.734 | 2.473 | 21.32x | 553,273 | 13,560 |

### Reverse Sorted (Worst Case)

| n | Insertion (ms) | Merge (ms) | Percepatan Merge | Perbandingan Insertion | Perbandingan Merge |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.385 | 0.086 | 4.50x | 4,935 | 365 |
| 373 | 5.526 | 0.405 | 13.64x | 69,063 | 1,758 |
| 646 | 18.162 | 0.754 | 24.10x | 206,960 | 3,351 |
| 919 | 37.681 | 1.142 | 33.00x | 419,281 | 4,992 |
| 1,192 | 61.014 | 1.474 | 41.40x | 705,381 | 6,734 |
| 1,465 | 93.482 | 1.949 | 47.97x | 1,065,070 | 8,566 |

## Ringkasan temuan

- Perbandingan insertion sort sesuai teori: ≈ n(n−1)/2 pada reverse (1.065.070 untuk n=1465),
  ≈ n²/4 pada random, dan merge sort ≈ n·log₂n.
- Pada data mendekati terurut dan n kecil (≲ 500), insertion sort sama cepat atau lebih cepat
  karena tanpa overhead rekursi dan alokasi list. Di atas itu merge sort unggul.
- Insertion sort in-place (memori O(1)); merge sort memakai memori tambahan O(n) karena slicing/merge.

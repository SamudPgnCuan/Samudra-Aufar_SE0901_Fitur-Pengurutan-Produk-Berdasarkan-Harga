"""Fitur urutkan produk berdasarkan harga: kedua algoritma (Insertion Sort dan
Merge Sort) langsung dijalankan pada seluruh dataset, lalu program menampilkan
waktu eksekusi + jumlah perbandingan masing-masing dan N produk termurah.

Jalankan:  python src/cheapest.py
"""
from pathlib import Path

from sorting import (
    IterativeInsertionSortStrategy,
    ProductCatalogSorter,
    RecursiveMergeSortStrategy,
    is_sorted_by_price,
    load_amazon_dataset,
)

TIMING_REPEATS = 5  # waktu = rata-rata beberapa kali jalan agar tidak noisy


def ask_int(prompt: str, low: int, high: int) -> int:
    while True:
        try:
            value = int(input(prompt))
            if low <= value <= high:
                return value
            print(f"Input harus di antara {low} sampai {high}.")
        except ValueError:
            print("Masukkan angka bulat yang valid!")


def show_cheapest(products, top_k: int) -> None:
    print(f"\n=== {top_k} PRODUK TERMURAH ===")
    for idx, item in enumerate(products[:top_k], start=1):
        main_category = item["category"].split("|")[0]
        name = item["product_name"]
        name = name if len(name) <= 60 else name[:60] + "..."
        print(f"{idx}. {item['discounted_price_raw']} | {name} [{main_category}]")


def main() -> None:
    csv_path = Path(__file__).resolve().parent / "amazon.csv"
    dataset, skipped = load_amazon_dataset(str(csv_path))
    total = len(dataset)
    print(f"Berhasil memuat {total} produk dari amazon.csv.")
    if skipped:
        print(f"({skipped} baris dilewati karena harga kosong/tidak valid)")

    top_k = ask_int(
        f"\nJumlah produk termurah yang ingin ditampilkan (1 - {total}): ", 1, total
    )

    # Strategy Pattern: satu context, algoritma diganti lewat set_strategy()
    sorter = ProductCatalogSorter(IterativeInsertionSortStrategy())
    res_ins = sorter.sort_by_cheapest(dataset, repeats=TIMING_REPEATS)

    sorter.set_strategy(RecursiveMergeSortStrategy())
    res_mrg = sorter.sort_by_cheapest(dataset, repeats=TIMING_REPEATS)

    for res in (res_ins, res_mrg):
        assert is_sorted_by_price(res["data"]), f"{res['algorithm']} menghasilkan urutan tidak valid!"

    print(f"\n=== HASIL PERBANDINGAN PADA {total} DATA "
          f"(waktu = rata-rata {TIMING_REPEATS} kali jalan) ===")
    print(f"{'Algoritma':<28}{'Waktu (ms)':>14}{'Perbandingan':>16}")
    for res in (res_ins, res_mrg):
        print(f"{res['algorithm']:<28}{res['execution_time_ms']:>14.4f}{res['comparisons']:>16,}")

    show_cheapest(res_mrg["data"], top_k)


if __name__ == "__main__":
    main()

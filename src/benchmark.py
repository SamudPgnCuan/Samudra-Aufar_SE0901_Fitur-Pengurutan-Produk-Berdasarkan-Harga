"""Benchmark Insertion Sort vs Merge Sort pada beberapa ukuran data.

Pengguna menentukan sendiri berapa banyak data set yang diuji dan ukuran masing-masing
(1 sampai jumlah data asli, yaitu 1465). Setiap data set diuji pada 4 skenario, lalu
program menampilkan tabel dan grafik.

Jalankan:  python src/benchmark.py                          (input interaktif)
           python src/benchmark.py --sizes 100,154,300,600  (tanpa input interaktif)
           python src/benchmark.py --show                   (tampilkan jendela grafik juga)
"""
import argparse
import csv
import random
from pathlib import Path
from typing import Dict, List

from sorting import (
    IterativeInsertionSortStrategy,
    ProductCatalogSorter,
    RecursiveMergeSortStrategy,
    is_sorted_by_price,
    load_amazon_dataset,
)

MIN_SIZE = 1
MAX_DATASETS = 20
RECOMMENDED_DATASETS = 6  # requirement tugas: minimal 6 ukuran data
NEW_DATA_FRACTION = 0.01  # porsi data baru pada skenario nearly sorted
TRIALS = 10

SCENARIOS = [
    "Already Sorted (Best Case)",
    "Nearly Sorted (99% terurut + 1% data baru)",
    "Random (Average Case)",
    "Reverse Sorted (Worst Case)",
]


# ------------------------------------------
# Persiapan data uji
# ------------------------------------------
def make_sample(dataset: List[Dict], n: int, rng: random.Random) -> List[Dict]:
    """Ambil n data acak tanpa pengembalian (n <= jumlah data asli)."""
    return rng.sample(dataset, n)


def build_scenarios(base: List[Dict], merge_sorter: ProductCatalogSorter) -> Dict[str, List[Dict]]:
    n = len(base)
    new_count = min(n, max(1, round(n * NEW_DATA_FRACTION)))  # minimal 1 data baru
    split_idx = n - new_count

    fully_sorted = merge_sorter.sort_by_cheapest(base)["data"]

    # Data lama diurutkan, sebagian kecil data baru (belum terurut) ditambahkan di akhir.
    # Dua bagian diambil dari `base` yang sama tetapi terpisah, jadi tidak ada duplikat.
    old_sorted = merge_sorter.sort_by_cheapest(base[:split_idx])["data"]
    nearly_sorted = old_sorted + base[split_idx:]

    return {
        SCENARIOS[0]: fully_sorted,
        SCENARIOS[1]: nearly_sorted,
        SCENARIOS[2]: base,
        SCENARIOS[3]: fully_sorted[::-1],
    }


# ------------------------------------------
# Eksekusi benchmark
# ------------------------------------------
def run_benchmark(dataset: List[Dict], sizes: List[int], trials: int) -> List[Dict]:
    ins_sorter = ProductCatalogSorter(IterativeInsertionSortStrategy())
    mrg_sorter = ProductCatalogSorter(RecursiveMergeSortStrategy())
    rng = random.Random(42)
    rows: List[Dict] = []

    print(f"\nUkuran data: {sizes} | {trials} kali jalan per pengujian")
    for n in sizes:
        print(f"  n = {n} ...", flush=True)
        inputs = build_scenarios(make_sample(dataset, n, rng), mrg_sorter)
        for scenario, data in inputs.items():
            res_i = ins_sorter.sort_by_cheapest(data, repeats=trials)
            res_m = mrg_sorter.sort_by_cheapest(data, repeats=trials)
            assert is_sorted_by_price(res_i["data"]) and is_sorted_by_price(res_m["data"])
            rows.append({
                "scenario": scenario,
                "n": n,
                "ins_time_ms": res_i["execution_time_ms"],
                "mrg_time_ms": res_m["execution_time_ms"],
                "ins_comp": res_i["comparisons"],
                "mrg_comp": res_m["comparisons"],
            })
    return rows


# ------------------------------------------
# Tabel
# ------------------------------------------
def build_markdown_table(rows: List[Dict]) -> str:
    lines = []
    for scenario in SCENARIOS:
        lines.append(f"### {scenario}\n")
        lines.append("| n | Insertion (ms) | Merge (ms) | Percepatan Merge | "
                     "Perbandingan Insertion | Perbandingan Merge |")
        lines.append("|---:|---:|---:|---:|---:|---:|")
        for r in (x for x in rows if x["scenario"] == scenario):
            speedup = r["ins_time_ms"] / r["mrg_time_ms"] if r["mrg_time_ms"] else float("nan")
            lines.append(
                f"| {r['n']:,} | {r['ins_time_ms']:.3f} | {r['mrg_time_ms']:.3f} | "
                f"{speedup:.2f}x | {r['ins_comp']:,} | {r['mrg_comp']:,} |"
            )
        lines.append("")
    return "\n".join(lines)


def save_csv(rows: List[Dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


# ------------------------------------------
# Grafik
# ------------------------------------------
def plot_results(rows: List[Dict], output_path: Path, show: bool) -> None:
    import matplotlib
    if not show:
        matplotlib.use("Agg")  # tanpa GUI, aman di server/headless
    import matplotlib.pyplot as plt

    min_n = min(r["n"] for r in rows)
    max_n = max(r["n"] for r in rows)
    margin = max(1.0, (max_n - min_n) * 0.04, max_n * 0.04)

    fig, axes = plt.subplots(2, len(SCENARIOS), figsize=(20, 9))
    for col, scenario in enumerate(SCENARIOS):
        subset = [r for r in rows if r["scenario"] == scenario]
        sizes = [r["n"] for r in subset]

        ax_t = axes[0, col]
        ax_t.plot(sizes, [r["ins_time_ms"] for r in subset], marker="o", linewidth=2, label="Insertion Sort")
        ax_t.plot(sizes, [r["mrg_time_ms"] for r in subset], marker="s", linewidth=2, label="Merge Sort")
        ax_t.set_title(f"{scenario}\n(Waktu Eksekusi)", fontsize=10, fontweight="bold")
        ax_t.set_xlabel("Ukuran Data (n)")
        ax_t.set_ylabel("Waktu (ms)")

        ax_c = axes[1, col]
        ax_c.plot(sizes, [r["ins_comp"] for r in subset], marker="o", linestyle="--", linewidth=2, label="Insertion Sort")
        ax_c.plot(sizes, [r["mrg_comp"] for r in subset], marker="s", linestyle="--", linewidth=2, label="Merge Sort")
        ax_c.set_title(f"{scenario}\n(Jumlah Perbandingan)", fontsize=10, fontweight="bold")
        ax_c.set_xlabel("Ukuran Data (n)")
        ax_c.set_ylabel("Jumlah Perbandingan")

        for ax in (ax_t, ax_c):
            ax.set_xlim(max(0, min_n - margin), max_n + margin)
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.legend(fontsize=8)

    n_range = f"n = {min_n:,}" if min_n == max_n else f"n = {min_n:,} s.d. {max_n:,}"
    plt.suptitle(
        f"Perbandingan Performa & Operasi: Insertion Sort vs Merge Sort ({n_range})",
        fontsize=13, fontweight="bold",
    )
    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    print(f"Grafik disimpan ke: {output_path}")
    if show:
        plt.show()
    plt.close(fig)


# ------------------------------------------
# Input pengguna
# ------------------------------------------
def ask_int(prompt: str, low: int, high: int) -> int:
    while True:
        try:
            value = int(input(prompt))
            if low <= value <= high:
                return value
            print(f"Input harus di antara {low} sampai {high}.")
        except ValueError:
            print("Masukkan angka bulat yang valid!")


def ask_sizes(upper: int) -> List[int]:
    """Tanya berapa banyak data set, lalu ukuran tiap data set."""
    count = ask_int(f"\nBerapa banyak data set yang ingin diuji? ({MIN_SIZE} - {MAX_DATASETS}): ",
                    MIN_SIZE, MAX_DATASETS)
    sizes: List[int] = []
    for i in range(1, count + 1):
        while True:
            n = ask_int(f"  Ukuran data set ke-{i} ({MIN_SIZE} - {upper}): ", MIN_SIZE, upper)
            if n in sizes:
                print(f"  Ukuran {n} sudah dipakai, masukkan ukuran yang berbeda.")
                continue
            sizes.append(n)
            break
    return sizes


def parse_sizes(text: str, upper: int) -> List[int]:
    try:
        sizes = [int(part) for part in text.split(",") if part.strip()]
    except ValueError:
        raise ValueError("--sizes harus berupa angka dipisah koma, contoh: 100,154,300")
    if not 1 <= len(sizes) <= MAX_DATASETS:
        raise ValueError(f"Jumlah data set harus 1 sampai {MAX_DATASETS}")
    if any(not MIN_SIZE <= n <= upper for n in sizes):
        raise ValueError(f"Setiap ukuran harus di antara {MIN_SIZE} dan {upper}")
    if len(set(sizes)) != len(sizes):
        raise ValueError("Ukuran data set tidak boleh ada yang sama")
    return sizes


# ------------------------------------------
# Main
# ------------------------------------------
def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Benchmark Insertion Sort vs Merge Sort")
    parser.add_argument("--show", action="store_true", help="tampilkan jendela grafik")
    parser.add_argument("--sizes", help="daftar ukuran data set dipisah koma (lewati input interaktif)")
    args = parser.parse_args(argv)

    base_dir = Path(__file__).resolve().parent
    dataset, skipped = load_amazon_dataset(str(base_dir / "amazon.csv"))
    print(f"Berhasil memuat {len(dataset)} produk dari amazon.csv.")
    if skipped:
        print(f"({skipped} baris dilewati karena harga kosong/tidak valid)")

    if args.sizes is not None:
        try:
            sizes = parse_sizes(args.sizes, len(dataset))
        except ValueError as err:
            parser.error(str(err))
    else:
        sizes = ask_sizes(len(dataset))
    sizes.sort()  # grafik dan tabel dibaca dari kecil ke besar

    if len(sizes) < RECOMMENDED_DATASETS:
        print(f"Catatan: requirement tugas meminta minimal {RECOMMENDED_DATASETS} ukuran data "
              f"(kamu memakai {len(sizes)}).")
    if sizes[0] < 50:
        print("Catatan: data sangat kecil membuat waktu eksekusi sangat singkat dan hasilnya "
              "bervariasi antar-jalan; bandingkan terutama lewat jumlah perbandingan.")

    rows = run_benchmark(dataset, sizes, TRIALS)

    table = build_markdown_table(rows)
    print("\n=== HASIL BENCHMARK ===\n")
    print(table)

    results_dir = base_dir.parent / "results"
    save_csv(rows, results_dir / "benchmark_results.csv")
    (results_dir / "benchmark_table.md").write_text(table, encoding="utf-8")
    print(f"Tabel disimpan ke: {results_dir}")

    plot_results(rows, base_dir.parent / "screenshots" / "benchmark_sorting.png", args.show)


if __name__ == "__main__":
    main()

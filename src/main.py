from abc import ABC, abstractmethod
import csv
from pathlib import Path
import random
import time
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt


# ==========================================
# 1. DATA LOADER & PREPROCESSING
# ==========================================
def load_amazon_dataset(filepath: str) -> List[Dict]:
    products = []
    with open(filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            raw_price = row.get("discounted_price", "").strip()
            clean_price_str = raw_price.replace("₹", "").replace(",", "")
            if clean_price_str:
                products.append({
                    "product_name": row.get("product_name", "Unknown"),
                    "category": row.get("category", "Unknown"),
                    "discounted_price_raw": raw_price,
                    "discounted_price": float(clean_price_str),
                })
    return products


# ==========================================
# 2. STRATEGY PATTERN INTERFACE
# ==========================================
class SortStrategy(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def sort(self, items: List[Dict]) -> Tuple[List[Dict], int]:
        """Mengembalikan tuple (sorted_items, jumlah_perbandingan)."""
        pass


# ==========================================
# 3. CONCRETE STRATEGIES (MANUAL SORTING)
# ==========================================
class IterativeInsertionSortStrategy(SortStrategy):
    @property
    def name(self) -> str:
        return "Insertion Sort (Iteratif)"

    def sort(self, items: List[Dict]) -> Tuple[List[Dict], int]:
        data = items.copy()
        comparisons = 0
        for i in range(1, len(data)):
            key_item = data[i]
            key_price = key_item["discounted_price"]
            j = i - 1

            while j >= 0:
                comparisons += 1
                if data[j]["discounted_price"] > key_price:
                    data[j + 1] = data[j]
                    j -= 1
                else:
                    break
            data[j + 1] = key_item
        return data, comparisons


class RecursiveMergeSortStrategy(SortStrategy):
    @property
    def name(self) -> str:
        return "Merge Sort (Rekursif)"

    def sort(self, items: List[Dict]) -> Tuple[List[Dict], int]:
        comparisons = [0]

        def _merge(left: List[Dict], right: List[Dict]) -> List[Dict]:
            merged = []
            i = j = 0
            while i < len(left) and j < len(right):
                comparisons[0] += 1
                if left[i]["discounted_price"] <= right[j]["discounted_price"]:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[j])
                    j += 1

            while i < len(left):
                merged.append(left[i])
                i += 1
            while j < len(right):
                merged.append(right[j])
                j += 1
            return merged

        def _merge_sort(sublist: List[Dict]) -> List[Dict]:
            if len(sublist) <= 1:
                return sublist
            mid = len(sublist) // 2
            left_sorted = _merge_sort(sublist[:mid])
            right_sorted = _merge_sort(sublist[mid:])
            return _merge(left_sorted, right_sorted)

        result = _merge_sort(items.copy())
        return result, comparisons[0]


# ==========================================
# 4. CONTEXT CLASS (TOOL MARKETPLACE)
# ==========================================
class ProductCatalogSorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy) -> None:
        self._strategy = strategy

    def sort_by_cheapest(self, products: List[Dict]) -> Dict:
        start_time = time.perf_counter()
        sorted_products, comparisons = self._strategy.sort(products)
        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return {
            "algorithm": self._strategy.name,
            "data": sorted_products,
            "execution_time_ms": elapsed_ms,
            "comparisons": comparisons,
        }


# ==========================================
# 5. BENCHMARK & VISUALISASI GRAFIK (HINGGA 1465)
# ==========================================
def run_benchmark_and_plot(dataset: List[Dict], output_path: Path) -> None:
    actual_size = len(dataset)  # 1465 data asli
    sizes = [100, 300, 600, 900, 1200, actual_size]
    scenarios = [
        "Nearly Sorted (Best/Incremental)",
        "Random (Average Case)",
        "Reverse Sorted (Worst Case)",
    ]

    ins_sorter = ProductCatalogSorter(IterativeInsertionSortStrategy())
    mrg_sorter = ProductCatalogSorter(RecursiveMergeSortStrategy())

    metrics = {
        scen: {
            "ins_time": [], "mrg_time": [],
            "ins_comp": [], "mrg_comp": [],
        }
        for scen in scenarios
    }

    random.seed(42)
    trials = 10

    print(f"\nMenjalankan benchmark 6 ukuran data (100 s.d. {actual_size})...")
    for n in sizes:
        base_sample = random.sample(dataset, n)
        sorted_sample = mrg_sorter.sort_by_cheapest(base_sample)["data"]

        # 95% sudah terurut + 5% data baru ditambahkan di akhir (pembaruan inkremental)
        split_idx = int(n * 0.95)
        nearly_sorted = sorted_sample[:split_idx] + random.sample(dataset, n - split_idx)
        random_case = base_sample.copy()
        reverse_sorted = sorted_sample[::-1]

        scenario_inputs = {
            "Nearly Sorted (Best/Incremental)": nearly_sorted,
            "Random (Average Case)": random_case,
            "Reverse Sorted (Worst Case)": reverse_sorted,
        }

        for scen_name, data_input in scenario_inputs.items():
            ins_t_list, mrg_t_list = [], []
            ins_c, mrg_c = 0, 0

            for _ in range(trials):
                res_i = ins_sorter.sort_by_cheapest(data_input)
                ins_t_list.append(res_i["execution_time_ms"])
                ins_c = res_i["comparisons"]

                res_m = mrg_sorter.sort_by_cheapest(data_input)
                mrg_t_list.append(res_m["execution_time_ms"])
                mrg_c = res_m["comparisons"]

            metrics[scen_name]["ins_time"].append(sum(ins_t_list) / trials)
            metrics[scen_name]["mrg_time"].append(sum(mrg_t_list) / trials)
            metrics[scen_name]["ins_comp"].append(ins_c)
            metrics[scen_name]["mrg_comp"].append(mrg_c)

    # Buat grafik 2 baris x 3 kolom
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))

    for col_idx, scen in enumerate(scenarios):
        # Baris 0: Waktu Eksekusi (ms)
        ax_time = axes[0, col_idx]
        ax_time.plot(sizes, metrics[scen]["ins_time"], marker="o", linewidth=2, label="Insertion Sort")
        ax_time.plot(sizes, metrics[scen]["mrg_time"], marker="s", linewidth=2, label="Merge Sort")
        ax_time.set_title(f"{scen}\n(Waktu Eksekusi)", fontsize=10, fontweight="bold")
        ax_time.set_xlabel("Ukuran Data (n)")
        ax_time.set_ylabel("Waktu (ms)")
        ax_time.set_xlim(50, 1520)
        ax_time.grid(True, linestyle="--", alpha=0.6)
        ax_time.legend(fontsize=8)

        # Baris 1: Jumlah Perbandingan
        ax_comp = axes[1, col_idx]
        ax_comp.plot(sizes, metrics[scen]["ins_comp"], marker="o", linestyle="--", linewidth=2, label="Insertion Sort")
        ax_comp.plot(sizes, metrics[scen]["mrg_comp"], marker="s", linestyle="--", linewidth=2, label="Merge Sort")
        ax_comp.set_title(f"{scen}\n(Jumlah Perbandingan)", fontsize=10, fontweight="bold")
        ax_comp.set_xlabel("Ukuran Data (n)")
        ax_comp.set_ylabel("Jumlah Perbandingan")
        ax_comp.set_xlim(50, 1520)
        ax_comp.grid(True, linestyle="--", alpha=0.6)
        ax_comp.legend(fontsize=8)

    plt.suptitle(
        f"Perbandingan Performa & Operasi: Insertion Sort vs Merge Sort (n = 100 s.d. {actual_size})",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    print(f"Grafik berhasil disimpan ke: {output_path}")
    plt.show()


# ==========================================
# 6. MAIN PROGRAM (LANGSUNG DUA ALGORITMA)
# ==========================================
if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "amazon.csv"
    chart_output_path = base_dir.parent / "screenshots" / "benchmark_sorting.png"

    dataset = load_amazon_dataset(str(csv_path))
    total_data = len(dataset)
    print(f"Berhasil memuat {total_data} produk dari amazon.csv.")

    # 1. Input jumlah produk termurah yang ingin ditampilkan
    while True:
        try:
            top_k = int(input(f"\nMasukkan jumlah produk termurah yang ingin ditampilkan (1 - {total_data}): "))
            if 1 <= top_k <= total_data:
                break
            print(f"Input harus di antara 1 sampai {total_data}.")
        except ValueError:
            print("Masukkan angka bulat yang valid!")

    # 2. Langsung jalankan kedua algoritma pada seluruh dataset
    sorter = ProductCatalogSorter(IterativeInsertionSortStrategy())
    res_ins = sorter.sort_by_cheapest(dataset)

    sorter.set_strategy(RecursiveMergeSortStrategy())
    res_mrg = sorter.sort_by_cheapest(dataset)

    print("\n=== HASIL PERBANDINGAN PADA SELURUH DATASET ===")
    print(f"[{res_ins['algorithm']}] Waktu: {res_ins['execution_time_ms']:.4f} ms | Perbandingan: {res_ins['comparisons']:,}")
    print(f"[{res_mrg['algorithm']}]     Waktu: {res_mrg['execution_time_ms']:.4f} ms | Perbandingan: {res_mrg['comparisons']:,}")

    # 3. Tampilkan N produk termurah sesuai input user
    print(f"\n=== {top_k} PRODUK TERMURAH ===")
    for idx, item in enumerate(res_mrg["data"][:top_k], start=1):
        main_category = item["category"].split("|")[0]
        print(f"{idx}. {item['discounted_price_raw']} | {item['product_name'][:60]}... [{main_category}]")

    # 4. Langsung jalankan benchmark & tampilkan grafik perbandingan
    run_benchmark_and_plot(dataset, chart_output_path)
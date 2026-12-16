"""Modul bersama: loader dataset, Strategy Pattern untuk algoritma pengurutan,
dan Context class yang dipakai oleh cheapest.py maupun benchmark.py.

Kedua algoritma diimplementasikan manual (tanpa sorted()/list.sort()).
"""
from abc import ABC, abstractmethod
import csv
import gc
import time
from typing import Dict, List, Tuple


# ==========================================
# 1. DATA LOADER & PREPROCESSING
# ==========================================
def load_amazon_dataset(filepath: str) -> Tuple[List[Dict], int]:
    """Membaca amazon.csv. Mengembalikan (produk, jumlah_baris_dilewati).

    Baris dilewati bila harga kosong atau formatnya tidak bisa diubah ke angka.
    """
    products: List[Dict] = []
    skipped = 0
    with open(filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            raw_price = (row.get("discounted_price") or "").strip()
            clean_price_str = raw_price.replace("₹", "").replace(",", "").strip()
            try:
                price = float(clean_price_str)
            except ValueError:
                skipped += 1
                continue
            products.append({
                "product_name": row.get("product_name") or "Unknown",
                "category": row.get("category") or "Unknown",
                "discounted_price_raw": raw_price,
                "discounted_price": price,
            })
    return products, skipped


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


# Daftar algoritma yang tersedia (dipakai menu pada cheapest.py)
AVAILABLE_STRATEGIES = {
    "1": IterativeInsertionSortStrategy,
    "2": RecursiveMergeSortStrategy,
}


# ==========================================
# 4. CONTEXT CLASS (FITUR URUTKAN PRODUK)
# ==========================================
class ProductCatalogSorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy) -> None:
        self._strategy = strategy

    def sort_by_cheapest(self, products: List[Dict], repeats: int = 1) -> Dict:
        """Urutkan dari termurah. Waktu dilaporkan sebagai rata-rata `repeats` kali
        jalan (garbage collector dimatikan sementara agar pengukuran stabil).
        Jumlah perbandingan deterministik, jadi cukup diambil dari satu kali jalan.
        """
        gc_was_enabled = gc.isenabled()
        gc.disable()
        try:
            total_ms = 0.0
            sorted_products: List[Dict] = []
            comparisons = 0
            for _ in range(max(1, repeats)):
                start = time.perf_counter()
                sorted_products, comparisons = self._strategy.sort(products)
                total_ms += (time.perf_counter() - start) * 1000
        finally:
            if gc_was_enabled:
                gc.enable()
        return {
            "algorithm": self._strategy.name,
            "data": sorted_products,
            "execution_time_ms": total_ms / max(1, repeats),
            "comparisons": comparisons,
        }


# ==========================================
# 5. UTILITAS
# ==========================================
def is_sorted_by_price(items: List[Dict]) -> bool:
    return all(
        items[i]["discounted_price"] <= items[i + 1]["discounted_price"]
        for i in range(len(items) - 1)
    )

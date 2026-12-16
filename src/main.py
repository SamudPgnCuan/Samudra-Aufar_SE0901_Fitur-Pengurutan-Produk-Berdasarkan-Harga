"""Menu utama. Setiap fitur juga bisa dijalankan langsung:
    python src/cheapest.py    -> urutkan & tampilkan produk termurah
    python src/benchmark.py   -> bandingkan algoritma di beberapa ukuran data
"""
import benchmark
import cheapest


def main() -> None:
    while True:
        print("\n=== FITUR PENGURUTAN PRODUK BERDASARKAN HARGA ===")
        print("1. Tampilkan produk termurah (kedua algoritma dibandingkan)")
        print("2. Benchmark Insertion Sort vs Merge Sort")
        print("0. Keluar")
        choice = input("Pilihan: ").strip()
        if choice == "1":
            cheapest.main()
        elif choice == "2":
            benchmark.main([])
        elif choice == "0":
            return
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()

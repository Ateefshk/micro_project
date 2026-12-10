import csv
import random
import time


SORT_SIZES = [100, 500, 1000, 2000, 5000]
SEARCH_SIZES = [1000, 10000, 100000, 1000000]
SEARCH_REPEATS = 200
CSV_FILE = "results.csv"
random.seed(42)


def make_data(size, data_type):
    numbers = [random.randint(1, size * 10) for _ in range(size)]
    if data_type == "random":
        return numbers
    ordered = list(range(1, size + 1))
    if data_type == "sorted":
        return ordered
    if data_type == "reverse":
        return ordered[::-1]
    raise ValueError("Unknown data type")


def bubble_sort(data):
    arr = data[:]
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


def insertion_sort(data):
    arr = data[:]
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


def is_sorted(arr):
    for i in range(len(arr) - 1):
        if arr[i] > arr[i + 1]:
            return False
    return True


def linear_search(arr, target):
    for i in range(len(arr)):
        if arr[i] == target:
            return i
    return -1


def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def time_sort(sort_function, data):
    start = time.perf_counter()
    result = sort_function(data)
    end = time.perf_counter()
    if not is_sorted(result):
        print("WARNING: sort produced a wrong answer!")
    return end - start


def time_search(search_function, arr, target, repeats):
    start = time.perf_counter()
    for _ in range(repeats):
        search_function(arr, target)
    end = time.perf_counter()
    return (end - start) / repeats


def run_sorting_study():
    rows = []
    for size in SORT_SIZES:
        for data_type in ("random", "sorted", "reverse"):
            data = make_data(size, data_type)
            for name, func in (("Bubble Sort", bubble_sort),
                               ("Insertion Sort", insertion_sort)):
                seconds = time_sort(func, data)
                rows.append(["Sorting", size, data_type, name, seconds])
    return rows


def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def run_searching_study():
    rows = []
    for size in SEARCH_SIZES:
        sorted_list = merge_sort(make_data(size, "random"))
        cases = (("best (first item)", sorted_list[0]),
                 ("average (middle item)", sorted_list[size // 2]),
                 ("worst (not present)", -1))
        for case_name, target in cases:
            lin_repeats = 5 if size >= 100000 else 50
            t_lin = time_search(linear_search, sorted_list, target, lin_repeats)
            t_bin = time_search(binary_search, sorted_list, target, SEARCH_REPEATS)
            rows.append(["Searching", size, case_name, "Linear Search", t_lin])
            rows.append(["Searching", size, case_name, "Binary Search", t_bin])
    return rows


def fmt(seconds):
    if seconds >= 1:
        return f"{seconds:.3f} s"
    if seconds >= 0.001:
        return f"{seconds * 1000:.3f} ms"
    return f"{seconds * 1000000:.2f} us"


def print_table(title, rows):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)
    print(f"{'Size':>9} | {'Data / Case':<22} | {'Algorithm':<15} | {'Runtime':>12}")
    print("-" * 72)
    for _, size, kind, algo, secs in rows:
        print(f"{size:>9,} | {kind:<22} | {algo:<15} | {fmt(secs):>12}")


def print_text_graph(title, rows, size, kind):
    chosen = [r for r in rows if r[1] == size and r[2] == kind]
    longest = max(r[4] for r in chosen)
    print(f"\n{title} (size={size:,}, {kind})")
    for _, _, _, algo, secs in chosen:
        bar = "#" * max(1, int(40 * secs / longest)) if longest > 0 else ""
        print(f"  {algo:<15} {bar} {fmt(secs)}")


def save_csv(rows):
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Study", "Input Size", "Data Type / Case",
                         "Algorithm", "Runtime (seconds)"])
        for study, size, kind, algo, secs in rows:
            writer.writerow([study, size, kind, algo, f"{secs:.9f}"])
    print(f"\nResults saved to {CSV_FILE}")


def print_summary(sort_rows, search_rows):
    print("\n" + "=" * 72)
    print("SUMMARY - which algorithm was faster?")
    print("=" * 72)
    for kind in ("random", "sorted", "reverse"):
        bub = sum(r[4] for r in sort_rows if r[2] == kind and r[3] == "Bubble Sort")
        ins = sum(r[4] for r in sort_rows if r[2] == kind and r[3] == "Insertion Sort")
        winner = "Insertion Sort" if ins < bub else "Bubble Sort"
        ratio = max(bub, ins) / min(bub, ins)
        print(f"Sorting, {kind:<8} data : {winner} won "
              f"(total {fmt(min(bub, ins))} vs {fmt(max(bub, ins))}, {ratio:.1f}x faster)")
    lin = sum(r[4] for r in search_rows if r[3] == "Linear Search"
              and r[2].startswith("worst"))
    bin_ = sum(r[4] for r in search_rows if r[3] == "Binary Search"
               and r[2].startswith("worst"))
    print(f"Searching, worst case   : Binary Search won ({fmt(bin_)} vs {fmt(lin)} total)")
    print("\nBig-O reminder:")
    print("  Bubble Sort    : best O(n), average O(n^2), worst O(n^2)  (with early stop)")
    print("  Insertion Sort : best O(n), average O(n^2), worst O(n^2)")
    print("  Linear Search  : best O(1), average O(n),   worst O(n)")
    print("  Binary Search  : best O(1), average O(log n), worst O(log n)")


def main():
    print("Sorting and Searching Performance Study")
    print("Running sorting tests (Bubble Sort on 5,000 items takes a few seconds)...")
    sort_rows = run_sorting_study()
    print("Running searching tests...")
    search_rows = run_searching_study()
    print_table("SORTING RESULTS", sort_rows)
    print_table("SEARCHING RESULTS", search_rows)
    print("\n" + "=" * 72)
    print("TEXT GRAPHS")
    print("=" * 72)
    for kind in ("random", "sorted", "reverse"):
        print_text_graph("Sorting", sort_rows, 2000, kind)
    for kind in ("best (first item)", "worst (not present)"):
        print_text_graph("Searching", search_rows, 1000000, kind)
    print_summary(sort_rows, search_rows)
    save_csv(sort_rows + search_rows)


if __name__ == "__main__":
    main()

# Sorting and Searching Performance Study

A beginner-friendly Python micro project that measures and compares **Bubble Sort vs Insertion Sort** and **Linear Search vs Binary Search**, then explains the results with Big-O time complexity.

- **Author:** Ateef Ameer Shaikh (Reg. No. 2023BCSE07AED509)
- **Under the supervision of:** Dr. Prasanth T
- **Institution:** Alliance School of Advanced Computing, Alliance University (Quasar Campus)

---

## What the project does

| Part | Algorithms | Data tested |
|------|-----------|-------------|
| Sorting | Bubble Sort, Insertion Sort | Random, already sorted, reverse-sorted lists of 100, 500, 1,000, 2,000 and 5,000 numbers |
| Searching | Linear Search, Binary Search | Sorted lists of 1,000, 10,000, 100,000 and 1,000,000 numbers; target at the start, in the middle, and not present |

Key points:

- Bubble and Insertion Sort are not tested on one million numbers because they are far too slow at that size.
- Binary Search needs a sorted list, so each search list is sorted first (with a small hand-written merge sort helper that is **not** part of the timed comparison).
- Runtime is measured with `time.perf_counter()`.
- Only built-in libraries are used: `random`, `time`, `csv`.

## Dataset used

No external dataset is downloaded. As in the project brief ("Data: Generated test data"), the program **creates its own test data** every time it runs, using only Python's built-in `random` module with a fixed seed (`42`), so results are repeatable.

| Data set | Used for | Sizes | How it is generated |
|----------|----------|-------|---------------------|
| Random list | Sorting | 100 to 5,000 | `random.randint(1, 10n)`; values may repeat |
| Sorted list | Sorting | 100 to 5,000 | Numbers 1, 2, 3, ..., n |
| Reverse list | Sorting | 100 to 5,000 | Numbers n, ..., 3, 2, 1 |
| Search list | Searching | 1,000 to 1,000,000 | Random numbers, sorted with a merge sort helper |

Generated data is used because it is repeatable, its size can be controlled exactly, and it has no privacy or licence issues.

## Project files

```
sorting-searching-study/
├── sorting_searching_study.py   # the complete program
├── results.csv                  # results from one run
├── output.txt                   # console output from one run
└── README.md
```

## How to run

1. Install Python 3.8 or newer (no extra packages needed).
2. Download or clone this repository.
3. Open a terminal in the project folder and run:

```bash
python sorting_searching_study.py
```

The full run takes roughly 5-10 seconds. It prints the result tables and text graphs, and creates `results.csv`.

## Output

The program prints:

1. A **sorting table** and a **searching table** (input size, data type or case, algorithm, runtime).
2. **Text-based bar graphs** drawn with `#` characters, for example:

```
Sorting (size=2,000, random)
  Bubble Sort     ######################################## 104.908 ms
  Insertion Sort  ################### 50.013 ms

Searching (size=1,000,000, worst (not present))
  Linear Search   ######################################## 46.145 ms
  Binary Search   # 1.43 us
```

3. A **summary** of which algorithm performed better.
4. A **CSV file** (`results.csv`) with columns: `Study, Input Size, Data Type / Case, Algorithm, Runtime (seconds)`.

## Sample results (one run)

### Sorting (5,000 numbers)

| Data type | Bubble Sort | Insertion Sort | Faster |
|-----------|-------------|----------------|--------|
| Random | 668.9 ms | 312.1 ms | Insertion (about 2.1x) |
| Already sorted | 152.7 us | 289.3 us | Bubble (about 1.9x) |
| Reverse sorted | 828.9 ms | 596.8 ms | Insertion (about 1.4x) |

### Searching (1,000,000 numbers)

| Case | Linear Search | Binary Search | Faster |
|------|---------------|---------------|--------|
| Target is first item | 1.15 us | 1.42 us | Roughly equal |
| Target is middle item | 21.6 ms | 1.50 us | Binary |
| Target not present | 46.1 ms | 1.43 us | Binary (about 32,000x) |

> Your numbers will differ because they depend on your computer. The *pattern* (which algorithm wins, and how time grows with size) stays the same.

## Big-O time complexity

| Algorithm | Best case | Average case | Worst case | Extra space |
|-----------|-----------|--------------|------------|-------------|
| Bubble Sort (with early stop) | O(n) | O(n^2) | O(n^2) | O(1) |
| Insertion Sort | O(n) | O(n^2) | O(n^2) | O(1) |
| Linear Search | O(1) | O(n) | O(n) | O(1) |
| Binary Search | O(1) | O(log n) | O(log n) | O(1) |

## Conclusions

- **Random and reverse-sorted data:** Insertion Sort was faster than Bubble Sort in every test, because it shifts items instead of making many swaps.
- **Already sorted data:** Both finish almost instantly (O(n)). Bubble Sort was slightly faster here because its early-stop check needs one pass of simple comparisons.
- **Growing size:** Doubling the input roughly quadrupled the time for both sorts, matching O(n^2).
- **Searching:** Binary Search stays almost flat as the list grows (O(log n)), while Linear Search grows in step with the list (O(n)). Binary Search needs sorted data, so it pays off when you search many times.
- **Rule of thumb:** Use Insertion Sort over Bubble Sort for small or nearly-sorted data; for large data use faster algorithms such as Merge Sort or Quick Sort. Use Binary Search whenever the data is sorted.

## Limitations

- Results vary slightly between runs and computers (background programs, CPU speed).
- Very small times (under a microsecond) are affected by timer noise.
- Only one random list is used per size, and Python itself adds overhead compared with compiled languages.

## Author

**Ateef Ameer Shaikh** - Alliance School of Advanced Computing, Alliance University


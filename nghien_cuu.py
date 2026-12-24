"""Đo thời gian thực tế và tính điểm hòa vốn cho 3 cách tra mã vận đơn."""
from bisect import bisect_left
import math
import random
import sys
import timeit


def binary_search_bisect(sorted_codes, target):
    idx = bisect_left(sorted_codes, target)
    return idx < len(sorted_codes) and sorted_codes[idx] == target


def measure(n, seed=19):
    rng = random.Random(seed)
    raw = [f"GH{k:07d}" for k in range(n)]
    rng.shuffle(raw)
    target = "GH9999999"  # Trường hợp xấu nhất (không tồn tại)

    sort_time = timeit.timeit(lambda: sorted(raw), number=3) / 3
    set_time = timeit.timeit(lambda: set(raw), number=3) / 3

    sorted_codes = sorted(raw)
    code_set = set(raw)

    linear_loops = 100 if n <= 10_000 else 20
    linear_time = timeit.timeit(lambda: target in sorted_codes, number=linear_loops) / linear_loops
    binary_time = timeit.timeit(lambda: binary_search_bisect(sorted_codes, target), number=5000) / 5000
    set_lookup_time = timeit.timeit(lambda: target in code_set, number=5000) / 5000

    list_bytes = sys.getsizeof(sorted_codes)
    set_bytes = sys.getsizeof(code_set)

    diff = linear_time - binary_time
    breakeven = math.ceil(sort_time / diff) if diff > 0 else float("inf")

    return {
        "n": n,
        "sort_ms": sort_time * 1000,
        "set_ms": set_time * 1000,
        "linear_us": linear_time * 1_000_000,
        "binary_us": binary_time * 1_000_000,
        "set_lookup_us": set_lookup_time * 1_000_000,
        "list_bytes": list_bytes,
        "set_bytes": set_bytes,
        "breakeven": breakeven,
    }


if __name__ == "__main__":
    print(f"{'n':>8} | {'Xếp (ms)':>10} | {'Dựng set (ms)':>13} | {'Tuần tự (µs)':>12} | {'Nhị phân (µs)':>13} | {'Set (µs)':>9} | {'List (B)':>10} | {'Set (B)':>10} | {'Hòa vốn':>8}")
    print("-" * 115)
    for size in (1_000, 10_000, 100_000):
        r = measure(size)
        print(
            f"{r['n']:>8,} | {r['sort_ms']:>10.4f} | {r['set_ms']:>13.4f} | "
            f"{r['linear_us']:>12.3f} | {r['binary_us']:>13.3f} | {r['set_lookup_us']:>9.3f} | "
            f"{r['list_bytes']:>10,} | {r['set_bytes']:>10,} | {r['breakeven']:>8}"
        )

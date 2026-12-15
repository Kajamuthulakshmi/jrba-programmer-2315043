"""Benchmark lookup speed for `x in list`, `binary_search`, and `x in set`."""

import random
import time

from algorithms import binary_search


def run_benchmark():
    """Time 500 random lookups across growing input sizes."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    lookups = 500
    rng = random.Random(42)

    print(f"{'n':>10} | {'x in list (ms)':>15} | {'binary_search (ms)':>18} | {'x in set (ms)':>14}")
    print("-" * 66)

    for n in sizes:
        sorted_list = list(range(n))
        lookup_set = set(sorted_list)
        targets = [rng.randint(0, n) for _ in range(lookups)]

        start = time.perf_counter()
        for target in targets:
            _ = target in sorted_list
        list_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        for target in targets:
            binary_search(sorted_list, target)
        bs_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        for target in targets:
            _ = target in lookup_set
        set_ms = (time.perf_counter() - start) * 1000

        print(f"{n:>10,} | {list_ms:>15.4f} | {bs_ms:>18.4f} | {set_ms:>14.4f}")


if __name__ == "__main__":
    run_benchmark()

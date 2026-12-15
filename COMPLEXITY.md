# Complexity Analysis (`algorithms.py`)

| Function | Time Complexity | Space Complexity | Reason |
| --- | --- | --- | --- |
| `binary_search` | O(log n) | O(1) | Halves the search range on each iteration using only three index variables (`low`, `mid`, `high`). |
| `merge_sort` | O(n log n) | O(n) | Splits the list across log n levels and merges n elements into new temporary lists without mutating the input. |
| `find_duplicates` | O(n) (plus O(d log d) to sort *d* duplicates) | O(n) | Performs one pass with O(1) average set lookups and stores seen and duplicate IDs in sets. |
| `top_k_heaviest` | O(n log n) | O(n) | Sorts all n `(parcel_id, weight_kg)` tuples by descending weight then ascending ID, and slices the top k. |
| `shortest_route` | O((V + E) log V) | O(V) | Dijkstra's algorithm pops each reachable town and relaxes each road edge once using a `heapq` min-heap. |

"""Core searching, sorting, duplicate detection, and routing algorithms for VPS."""

import heapq


def binary_search(sorted_items, target):
    """Return the index of target in a sorted list, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        guess = sorted_items[mid]
        if guess == target:
            return mid
        if guess < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


# AI-assisted (Gemini), checked by me
def _merge(left, right, key_fn):
    """Merge two sorted lists stably using key_fn."""
    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # Use <= so equal-key items from the left half stay before the right half.
        if key_fn(left[i]) <= key_fn(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def merge_sort(items, key=None):
    """Return a new stably sorted list in ascending order using merge sort."""
    if len(items) <= 1:
        return list(items)

    key_fn = (lambda item: item) if key is None else key
    mid = len(items) // 2
    left_sorted = merge_sort(items[:mid], key=key)
    right_sorted = merge_sort(items[mid:], key=key)
    return _merge(left_sorted, right_sorted, key_fn)


def find_duplicates(ids):
    """Return sorted unique ids that appear more than once in O(n) average time."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    return sorted(duplicates)


def top_k_heaviest(parcels, k):
    """Return the ids of the k heaviest parcels, breaking weight ties by smaller id."""
    if k <= 0 or not parcels:
        return []

    ranked = sorted(parcels, key=lambda item: (-item[1], item[0]))
    return [parcel_id for parcel_id, _ in ranked[:k]]


def build_graph(rows):
    """Build an undirected weighted adjacency dictionary from (town_a, town_b, km) rows."""
    graph = {}

    for town_a, town_b, km in rows:
        distance = float(km) if isinstance(km, str) and "." in km else int(km) if isinstance(km, str) else km
        graph.setdefault(town_a, {})
        graph.setdefault(town_b, {})

        if town_b not in graph[town_a] or distance < graph[town_a][town_b]:
            graph[town_a][town_b] = distance
        if town_a not in graph[town_b] or distance < graph[town_b][town_a]:
            graph[town_b][town_a] = distance

    return graph


# AI-assisted (Gemini), checked by me
def shortest_route(graph, start, end):
    """Find the shortest route between start and end using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    pq = [(0, start)]
    distances = {start: 0}
    previous = {}

    while pq:
        current_dist, current_town = heapq.heappop(pq)
        if current_dist > distances.get(current_town, float("inf")):
            continue
        if current_town == end:
            break

        for neighbour, weight in graph[current_town].items():
            new_dist = current_dist + weight
            if new_dist < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_dist
                previous[neighbour] = current_town
                heapq.heappush(pq, (new_dist, neighbour))

    if end not in distances:
        return (None, [])

    path = []
    node = end
    while node is not None:
        path.append(node)
        node = previous.get(node)
    path.reverse()

    return (distances[end], path)

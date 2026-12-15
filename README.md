# Vaigai Parcel Service (VPS)

A Python standard-library command-line tool and module suite for **Vaigai Parcel Service (VPS)** in Tiruchirappalli. It implements core searching/sorting/routing algorithms, object-oriented parcel pricing and hub tracking, messy CSV booking validation and JSON export, and a debugged monthly billing module tested with `pytest`.

## Setup and Running

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
   On macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install the only external dependency (`pytest`):
   ```bash
   pip install -r requirements.txt
   ```

3. Run all automated tests from the repository root:
   ```bash
   python -m pytest -v
   ```

4. Run the lookup benchmark (`algorithms.py`):
   ```bash
   python bench.py
   ```

## `vps.py` CLI Commands

| Command | What it does | Exit codes |
| --- | --- | --- |
| `python vps.py summary <bookings.csv>` | Validates the CSV and prints 4 summary lines: valid bookings count, rejected rows count, total charge in Rs, and service counts sorted A–Z. | `0` on success; `1` if the file is not found (`stderr` message, no traceback). |
| `python vps.py export <bookings.csv> <output.json>` | Validates the CSV, creates parent folders if needed, writes a JSON report (`valid_count`, `rejected`, `total_charge`, `parcels`), and prints confirmation. | `0` on success; `1` if the input file is not found (`stderr` message, no traceback). |
| `python vps.py route <from> <to> [--roads <file>]` | Finds the shortest van route using Dijkstra's algorithm (`data/roads.csv` by default, or `--roads <file>`), printing the town path and distance or a no-route notice. | `0` on success (including when no route exists between two known towns); `1` if the roads file is missing or a town is unknown (`stderr` message, no traceback). |

## Project Structure

- `algorithms.py` — `binary_search`, `merge_sort`, `find_duplicates`, `top_k_heaviest`, `build_graph`, `shortest_route`
- `COMPLEXITY.md` — Time and space Big-O analysis for the five algorithm functions
- `bench.py` — Lookup timing benchmark comparing `x in list`, `binary_search`, and `x in set`
- `models.py` — `InvalidStatusError`, `Parcel`, `StandardParcel`, `ExpressParcel`, `FragileParcel`, `make_parcel`, and `Hub`
- `vps.py` — `load_bookings` and the `summary`, `export`, and `route` CLI commands
- `billing.py` — Debugged monthly billing calculations
- `tests/test_vps.py` — Automated `pytest` test suite covering all four modules
- `data/roads.csv` & `data/bookings.csv` — Official road network and booking spreadsheet data
- `BUGS.md` — Log of the 6 bugs found and fixed in `billing.py`
- `.github/workflows/tests.yml` — GitHub Actions CI workflow running `pytest`

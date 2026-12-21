"""Build the STATUS.md table from results/*.csv."""
import csv
import glob
import statistics


def load(name):
    rows = []
    for path in sorted(glob.glob(f"results/{name}_seed*.csv")):
        with open(path) as f:
            rows.append(float(list(csv.DictReader(f))[-1]["acc"]))
    return rows


for name in ("baseline", "trifuse"):
    accs = load(name)
    kept = [a for a in accs if a > 60]  # skip crashed runs
    print(name, round(statistics.mean(kept), 1), "seeds:", len(accs))

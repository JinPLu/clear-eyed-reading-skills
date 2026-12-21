import csv


def load_labels(path):
    """Team name for each ticket, exactly as written in the export."""
    with open(path) as f:
        return {row["ticket_id"]: row["team"] for row in csv.DictReader(f)}

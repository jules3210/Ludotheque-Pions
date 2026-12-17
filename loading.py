
import csv


def read_csv(path):
    lines = []

    with open(path, mode="r", encoding="utf-8-sig", newline="") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            lines.append(row)

    return lines

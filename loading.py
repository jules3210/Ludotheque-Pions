import csv

def read_csv(path):
    """
    reads a csv file and returns a list of every item

    :param path: path to csv file
    :return: list
    """
    lines = []
    with open(path, encoding="utf-8-sig", newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            lines.append(row)
    return lines
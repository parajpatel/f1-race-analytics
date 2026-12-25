"""Pull the seasons we need out of a local clone of F1DB and save them as CSVs.

You only need this to refresh the data. The CSVs are already in data/.

    git clone --depth 1 https://github.com/f1db/f1db.git
    python scripts/extract_f1db.py path/to/f1db
"""
import csv
import sys
from pathlib import Path

import yaml

FIRST_SEASON = 2014  # start of the turbo-hybrid era
OUT = Path(__file__).resolve().parent.parent / "data"
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load(path):
    if not path.exists():
        return []
    return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader) or []


def seconds(value):
    """'1:29.179' -> 89.179"""
    if not value:
        return None
    total = 0.0
    for part in str(value).split(":"):
        total = total * 60 + float(part)
    return round(total, 3)


def write(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main(repo):
    src = Path(repo) / "src" / "data"
    races, results, qualifying = [], [], []

    for season in sorted((src / "seasons").iterdir()):
        if int(season.name) < FIRST_SEASON:
            continue
        for folder in sorted((season / "races").glob("*")):
            race_results = load(folder / "race-results.yml")
            if not race_results:
                continue  # not run yet, or cancelled
            race = load(folder / "race.yml")
            race_id = race["id"]
            races.append([race_id, int(season.name), race["round"], race["date"],
                          race["grandPrixId"], race["circuitId"]])
            for r in race_results:
                pos, grid = r.get("position"), r.get("gridPosition")
                results.append([
                    race_id, r["driverId"], r["constructorId"],
                    grid if isinstance(grid, int) else None,
                    pos if isinstance(pos, int) else None,
                    "FINISHED" if isinstance(pos, int) else pos,
                    r.get("points") or 0, r.get("reasonRetired")])
            for q in load(folder / "qualifying-results.yml"):
                qualifying.append([race_id, q["driverId"], q["constructorId"],
                                   *(seconds(q.get(s)) for s in ("q1", "q2", "q3"))])

    def names(folder, wanted):
        return [[i, load(src / folder / f"{i}.yml")["name"]] for i in sorted(wanted)]

    write("races", ["race_id", "season", "round", "date", "grand_prix", "circuit_id"], races)
    write("results", ["race_id", "driver_id", "constructor_id", "grid", "finish",
                      "status", "points", "reason_retired"], results)
    write("qualifying", ["race_id", "driver_id", "constructor_id", "q1", "q2", "q3"], qualifying)
    write("drivers", ["driver_id", "name"], names("drivers", {r[1] for r in results + qualifying}))
    write("constructors", ["constructor_id", "name"],
          names("constructors", {r[2] for r in results + qualifying}))
    write("circuits", ["circuit_id", "name"], names("circuits", {r[5] for r in races}))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

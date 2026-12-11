"""
import_data.py
--------------
Loads real Formula 1 data (2019-2025) from the CSV files in the data/ folder
into MySQL, so the system starts with thousands of genuine results.

Source of the data: Jolpica F1 API (successor of the Ergast API).
Records that already exist are skipped (INSERT IGNORE), so importing
twice does not create duplicates.
"""

import csv
import os

import db
from utils import heading, confirm

DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def read_csv(filename):
    """Read a CSV file and return a list of dictionaries (one per row)."""
    path = os.path.join(DATA_FOLDER, filename)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def id_lookup(cur, sql):
    """Build a dictionary that maps a reference key to its database ID."""
    cur.execute(sql)
    lookup = {}
    for ref, row_id in cur.fetchall():
        lookup[ref] = row_id
    return lookup


def current_drivers(results):
    """Drivers who took part in the most recent race are treated as 'current'."""
    last = max((int(r["season"]), int(r["round"])) for r in results)
    current = set()
    for r in results:
        if (int(r["season"]), int(r["round"])) == last:
            current.add(r["driver_ref"])
    return current


def import_all():
    heading("Import Real F1 Data (2019-2025)")
    try:
        teams = read_csv("teams.csv")
        drivers = read_csv("drivers.csv")
        circuits = read_csv("circuits.csv")
        races = read_csv("races.csv")
        results = read_csv("results.csv")
    except FileNotFoundError as e:
        print("  CSV file missing:", e.filename)
        return

    print(f"  Found {len(teams)} teams, {len(drivers)} drivers, {len(circuits)} circuits,")
    print(f"  {len(races)} races and {len(results)} results.")
    if not confirm("Import them now?"):
        return

    con = db.get_connection()
    cur = con.cursor()

    # 1. Teams
    cur.executemany(
        "INSERT IGNORE INTO teams (team_ref, name, nationality) VALUES (%s, %s, %s)",
        [(t["team_ref"], t["name"], t["nationality"]) for t in teams],
    )
    print(f"  Teams added    : {cur.rowcount}")
    team_ids = id_lookup(cur, "SELECT team_ref, team_id FROM teams")

    # 2. Drivers (only drivers in the latest race keep a current team)
    current = current_drivers(results)
    rows = []
    for d in drivers:
        team_id = team_ids[d["team_ref"]] if d["driver_ref"] in current else None
        rows.append((d["driver_ref"], d["code"] or None, d["first_name"], d["last_name"],
                     d["nationality"], d["dob"], team_id))
    cur.executemany(
        """INSERT IGNORE INTO drivers
           (driver_ref, code, first_name, last_name, nationality, dob, team_id)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        rows,
    )
    print(f"  Drivers added  : {cur.rowcount}")
    driver_ids = id_lookup(cur, "SELECT driver_ref, driver_id FROM drivers")

    # 3. Circuits
    cur.executemany(
        "INSERT IGNORE INTO circuits (circuit_ref, name, location, country) VALUES (%s, %s, %s, %s)",
        [(c["circuit_ref"], c["name"], c["location"], c["country"]) for c in circuits],
    )
    print(f"  Circuits added : {cur.rowcount}")
    circuit_ids = id_lookup(cur, "SELECT circuit_ref, circuit_id FROM circuits")

    # 4. Races
    cur.executemany(
        "INSERT IGNORE INTO races (season, round_no, name, circuit_id, race_date) VALUES (%s, %s, %s, %s, %s)",
        [(r["season"], r["round"], r["name"], circuit_ids[r["circuit_ref"]], r["race_date"])
         for r in races],
    )
    print(f"  Races added    : {cur.rowcount}")

    # Races are identified by (season, round), so build that lookup
    cur.execute("SELECT season, round_no, race_id FROM races")
    race_ids = {}
    for season, round_no, race_id in cur.fetchall():
        race_ids[(season, round_no)] = race_id

    # 5. Results
    rows = []
    for r in results:
        race_id = race_ids[(int(r["season"]), int(r["round"]))]
        rows.append((race_id, driver_ids[r["driver_ref"]], team_ids[r["team_ref"]],
                     r["grid"], r["position"], r["points"], r["status"]))
    cur.executemany(
        """INSERT IGNORE INTO results
           (race_id, driver_id, team_id, grid, position, points, status)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        rows,
    )
    print(f"  Results added  : {cur.rowcount}")

    con.commit()
    cur.close()
    con.close()
    print("\n  Import complete.")

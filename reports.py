"""
reports.py
----------
Read-only reports built from the database:
  * Drivers' and Constructors' championship standings (with CSV export)
  * Head-to-head comparison of two drivers in a season
  * Career profile of a driver
  * Race predictor based on recent form, and a test of how accurate it is
"""

import csv
import os

import db
import drivers
import races
from utils import heading, print_table, get_int, confirm, pause

EXPORT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")
FORM_RACES = 3   # predictor looks at a driver's last 3 races


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def ask_season():
    races.list_seasons()
    return get_int("Season: ", 1950, 2100)


def is_finished(status):
    """A driver 'finished' if classified at the end: Finished, Lapped or '+1 Lap' etc."""
    return status == "Finished" or status == "Lapped" or status.startswith("+")


def export_csv(filename, headers, rows):
    """Save a report to a CSV file inside the exports folder (file handling)."""
    if not os.path.exists(EXPORT_FOLDER):
        os.mkdir(EXPORT_FOLDER)
    path = os.path.join(EXPORT_FOLDER, filename)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  Saved to {path}")


def add_rank(rows):
    """Put a position number (1, 2, 3...) in front of every row."""
    ranked = []
    for i in range(len(rows)):
        ranked.append((i + 1,) + tuple(rows[i]))
    return ranked


# ---------------------------------------------------------------------------
# Championship standings
# ---------------------------------------------------------------------------
def driver_standings():
    heading("Drivers' Championship")
    season = ask_season()
    rows = db.fetch_all(
        """
        SELECT CONCAT(d.first_name, ' ', d.last_name),
               GROUP_CONCAT(DISTINCT t.name SEPARATOR ' / '),
               COUNT(*), SUM(res.position = 1), SUM(res.position <= 3), SUM(res.points)
        FROM results res
        JOIN races r   ON r.race_id   = res.race_id
        JOIN drivers d ON d.driver_id = res.driver_id
        JOIN teams t   ON t.team_id   = res.team_id
        WHERE r.season = %s
        GROUP BY d.driver_id, d.first_name, d.last_name
        ORDER BY SUM(res.points) DESC, SUM(res.position = 1) DESC
        """,
        (season,),
    )
    headers = ["Pos", "Driver", "Team", "Races", "Wins", "Podiums", "Points"]
    rows = add_rank(rows)
    print(f"\nSeason {season} (Grand Prix points only, sprint races not included)\n")
    print_table(headers, rows)
    if rows and confirm("\nExport to CSV file?"):
        export_csv(f"driver_standings_{season}.csv", headers, rows)


def constructor_standings():
    heading("Constructors' Championship")
    season = ask_season()
    rows = db.fetch_all(
        """
        SELECT t.name, SUM(res.position = 1), SUM(res.position <= 3), SUM(res.points)
        FROM results res
        JOIN races r ON r.race_id = res.race_id
        JOIN teams t ON t.team_id = res.team_id
        WHERE r.season = %s
        GROUP BY t.team_id, t.name
        ORDER BY SUM(res.points) DESC
        """,
        (season,),
    )
    headers = ["Pos", "Team", "Wins", "Podiums", "Points"]
    rows = add_rank(rows)
    print(f"\nSeason {season} (Grand Prix points only, sprint races not included)\n")
    print_table(headers, rows)
    if rows and confirm("\nExport to CSV file?"):
        export_csv(f"constructor_standings_{season}.csv", headers, rows)


# ---------------------------------------------------------------------------
# Head-to-head
# ---------------------------------------------------------------------------
def season_results(driver_id, season):
    """Return {race_id: (position, points)} for one driver in one season."""
    rows = db.fetch_all(
        """
        SELECT res.race_id, res.position, res.points
        FROM results res JOIN races r ON r.race_id = res.race_id
        WHERE res.driver_id = %s AND r.season = %s
        """,
        (driver_id, season),
    )
    data = {}
    for race_id, position, points in rows:
        data[race_id] = (position, float(points))
    return data


def head_to_head():
    heading("Head-to-Head")
    season = ask_season()
    print("\nFirst driver:")
    d1 = drivers.choose_driver()
    print("\nSecond driver:")
    d2 = drivers.choose_driver()
    if d1 is None or d2 is None or d1 == d2:
        print("  Please choose two different drivers.")
        return

    name1 = db.fetch_one("SELECT last_name FROM drivers WHERE driver_id = %s", (d1,))[0]
    name2 = db.fetch_one("SELECT last_name FROM drivers WHERE driver_id = %s", (d2,))[0]
    res1 = season_results(d1, season)
    res2 = season_results(d2, season)

    # Only compare races that BOTH drivers took part in
    common = [race_id for race_id in res1 if race_id in res2]
    if len(common) == 0:
        print(f"  {name1} and {name2} did not race against each other in {season}.")
        return

    ahead1 = ahead2 = 0
    for race_id in common:
        if res1[race_id][0] < res2[race_id][0]:
            ahead1 += 1
        else:
            ahead2 += 1

    def stats(res):
        positions = [res[r][0] for r in common]
        points = sum(res[r][1] for r in common)
        wins = positions.count(1)
        best = min(positions)
        average = round(sum(positions) / len(positions), 1)
        return points, wins, best, average

    p1, w1, b1, a1 = stats(res1)
    p2, w2, b2, a2 = stats(res2)

    print(f"\n{season}: {len(common)} races where both competed\n")
    print_table(
        ["", name1, name2],
        [
            ("Finished ahead", ahead1, ahead2),
            ("Points", p1, p2),
            ("Wins", w1, w2),
            ("Best finish", b1, b2),
            ("Average finish", a1, a2),
        ],
    )
    if ahead1 != ahead2:
        winner = name1 if ahead1 > ahead2 else name2
        print(f"\n  {winner} wins the head-to-head battle!")
    else:
        print("\n  It's a tie!")


# ---------------------------------------------------------------------------
# Driver career profile
# ---------------------------------------------------------------------------
def driver_profile():
    heading("Driver Profile")
    driver_id = drivers.choose_driver()
    if driver_id is None:
        return
    rows = db.fetch_all(
        """
        SELECT r.season, GROUP_CONCAT(DISTINCT t.name SEPARATOR ' / '),
               COUNT(*), SUM(res.position = 1), SUM(res.position <= 3),
               MIN(res.position), SUM(res.points)
        FROM results res
        JOIN races r ON r.race_id = res.race_id
        JOIN teams t ON t.team_id = res.team_id
        WHERE res.driver_id = %s
        GROUP BY r.season
        ORDER BY r.season
        """,
        (driver_id,),
    )
    print()
    print_table(["Season", "Team", "Races", "Wins", "Podiums", "Best", "Points"], rows)
    if len(rows) == 0:
        return

    # Career totals, worked out in Python from the season rows
    total_races = sum(row[2] for row in rows)
    total_wins = sum(row[3] for row in rows)
    total_podiums = sum(row[4] for row in rows)
    total_points = sum(row[6] for row in rows)
    statuses = db.fetch_all("SELECT status FROM results WHERE driver_id = %s", (driver_id,))
    dnfs = 0
    for (status,) in statuses:
        if not is_finished(status):
            dnfs += 1

    print("\nCareer totals (seasons in database)")
    print(f"  Races   : {total_races}")
    print(f"  Wins    : {total_wins}  ({total_wins * 100 // total_races}% win rate)")
    print(f"  Podiums : {total_podiums}")
    print(f"  Points  : {total_points}")
    print(f"  DNFs    : {dnfs}")


# ---------------------------------------------------------------------------
# Race predictor
# ---------------------------------------------------------------------------
# Idea: a driver who finished well in their last few races will probably
# finish well again. We average each driver's last 3 finishing positions
# and sort from best (lowest) average to worst.

def load_history():
    """All results, oldest race first: (season, round, driver_id, position, grid)."""
    return db.fetch_all(
        """
        SELECT r.season, r.round_no, res.driver_id, res.position, res.grid
        FROM results res JOIN races r ON r.race_id = res.race_id
        ORDER BY r.season, r.round_no
        """
    )


def recent_form(history, season, round_no):
    """
    Return {driver_id: [last 3 positions]} using only races that happened
    BEFORE the given race, so the predictor never 'sees the future'.
    """
    form = {}
    for s, rnd, driver_id, position, grid in history:
        if (s, rnd) >= (season, round_no):
            break                       # history is sorted, so we can stop here
        if driver_id not in form:
            form[driver_id] = []
        form[driver_id].append(position)
        if len(form[driver_id]) > FORM_RACES:
            form[driver_id].pop(0)      # keep only the most recent races
    return form


def predict_order(history, season, round_no, driver_ids):
    """Return a list of (average position, driver_id), best first."""
    form = recent_form(history, season, round_no)
    scores = []
    for driver_id in driver_ids:
        if driver_id in form:
            average = sum(form[driver_id]) / len(form[driver_id])
        else:
            average = 99.0              # no previous races: put at the back
        scores.append((average, driver_id))
    scores.sort()
    return scores


def actual_results(history, season, round_no):
    """Return {driver_id: (position, grid)} for one race."""
    actual = {}
    for s, rnd, driver_id, position, grid in history:
        if s == season and rnd == round_no:
            actual[driver_id] = (position, grid)
    return actual


def predict_race():
    heading("Race Predictor")
    season = ask_season()
    races.view_calendar(season)
    round_no = get_int("\nRound to predict: ", 1, 30)

    history = load_history()
    actual = actual_results(history, season, round_no)
    if actual:
        driver_ids = list(actual.keys())        # race already happened
    else:                                        # future race: use current drivers
        driver_ids = [r[0] for r in db.fetch_all(
            "SELECT driver_id FROM drivers WHERE team_id IS NOT NULL")]

    names = {}
    for driver_id, name in db.fetch_all(
            "SELECT driver_id, CONCAT(first_name, ' ', last_name) FROM drivers"):
        names[driver_id] = name

    prediction = predict_order(history, season, round_no, driver_ids)
    rows = []
    for i in range(min(10, len(prediction))):
        average, driver_id = prediction[i]
        form_text = "no data" if average == 99.0 else str(round(average, 1))
        actual_text = actual[driver_id][0] if driver_id in actual else "-"
        rows.append((i + 1, names[driver_id], form_text, actual_text))

    print(f"\nPredicted top 10 (based on average of last {FORM_RACES} finishes)\n")
    print_table(["Pred", "Driver", "Avg last 3", "Actual"], rows)

    if actual:
        predicted_top10 = [d for avg, d in prediction[:10]]
        hits = 0
        for driver_id in predicted_top10:
            if actual[driver_id][0] <= 10:
                hits += 1
        print(f"\n  {hits} of the 10 predicted drivers really finished in the top 10.")


def test_predictor():
    """Check the predictor on every race of a season and compare it with
    a simple rule: 'the top 10 on the starting grid will finish top 10'."""
    heading("Test the Predictor on a Whole Season")
    season = ask_season()
    history = load_history()

    rounds = []
    for s, rnd, d, p, g in history:
        if s == season and rnd not in rounds:
            rounds.append(rnd)
    if len(rounds) == 0:
        print("  No results for that season.")
        return

    form_hits = grid_hits = total = 0
    for rnd in rounds:
        actual = actual_results(history, season, rnd)
        prediction = predict_order(history, season, rnd, list(actual.keys()))
        for average, driver_id in prediction[:10]:
            if actual[driver_id][0] <= 10:
                form_hits += 1
        for driver_id in actual:
            position, grid = actual[driver_id]
            if 1 <= grid <= 10 and position <= 10:
                grid_hits += 1
        total += 10

    print(f"\nSeason {season}: {len(rounds)} races, {total} top-10 places to guess\n")
    print_table(
        ["Method", "Correct", "Accuracy"],
        [
            ("Recent form (last 3 races)", form_hits, f"{form_hits * 100 / total:.1f}%"),
            ("Starting grid (top 10)", grid_hits, f"{grid_hits * 100 / total:.1f}%"),
        ],
    )
    print("\n  Note: the grid is only known after qualifying, while recent form")
    print("  can be used days before the race weekend starts.")


def menu():
    while True:
        heading("Standings & Reports Menu")
        print("1. Drivers' championship standings")
        print("2. Constructors' championship standings")
        print("3. Head-to-head: compare two drivers")
        print("4. Driver career profile")
        print("5. Race predictor")
        print("6. Test predictor accuracy on a season")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        elif choice == "1":
            driver_standings()
        elif choice == "2":
            constructor_standings()
        elif choice == "3":
            head_to_head()
        elif choice == "4":
            driver_profile()
        elif choice == "5":
            predict_race()
        elif choice == "6":
            test_predictor()
        else:
            print("  Invalid choice.")
        pause()

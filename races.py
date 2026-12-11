"""
races.py
--------
CRUD operations for circuits and for races (the season calendar).
"""

import db
from utils import heading, print_table, get_text, get_int, get_date, confirm, pause, make_ref


# ---------------------------------------------------------------------------
# Circuits
# ---------------------------------------------------------------------------
def view_circuits():
    heading("Circuits")
    rows = db.fetch_all(
        """
        SELECT c.circuit_id, c.name, c.location, c.country, COUNT(r.race_id)
        FROM circuits c LEFT JOIN races r ON r.circuit_id = c.circuit_id
        GROUP BY c.circuit_id, c.name, c.location, c.country
        ORDER BY c.country
        """
    )
    print_table(["ID", "Circuit", "Location", "Country", "Races held"], rows)


def add_circuit():
    heading("Add Circuit")
    name = get_text("Circuit name: ", 60)
    location = get_text("City / location: ", 40)
    country = get_text("Country: ", 40)
    if db.execute(
        "INSERT INTO circuits (circuit_ref, name, location, country) VALUES (%s, %s, %s, %s)",
        (make_ref(name), name, location, country),
    ) == 1:
        print(f"  Circuit '{name}' added.")


def choose_circuit():
    view_circuits()
    circuit_id = get_int("\nEnter circuit ID (0 to cancel): ", 0)
    if circuit_id == 0:
        return None
    if db.fetch_one("SELECT circuit_id FROM circuits WHERE circuit_id = %s", (circuit_id,)) is None:
        print("  No circuit with that ID.")
        return None
    return circuit_id


# ---------------------------------------------------------------------------
# Races
# ---------------------------------------------------------------------------
def list_seasons():
    """Print the seasons that have races stored."""
    rows = db.fetch_all("SELECT DISTINCT season FROM races ORDER BY season")
    seasons = [str(r[0]) for r in rows]
    print("Seasons in database:", ", ".join(seasons) if seasons else "none")


def view_calendar(season=None):
    heading("Race Calendar")
    if season is None:
        list_seasons()
        season = get_int("Season to show: ", 1950, 2100)
    # Sub-query finds the winner (position 1) of each race, if results exist
    rows = db.fetch_all(
        """
        SELECT r.round_no, r.name, c.country, r.race_date,
               (SELECT CONCAT(d.first_name, ' ', d.last_name)
                FROM results res JOIN drivers d ON d.driver_id = res.driver_id
                WHERE res.race_id = r.race_id AND res.position = 1) AS winner
        FROM races r JOIN circuits c ON c.circuit_id = r.circuit_id
        WHERE r.season = %s
        ORDER BY r.round_no
        """,
        (season,),
    )
    print(f"\nSeason {season}\n")
    print_table(["Round", "Race", "Country", "Date", "Winner"], rows)


def choose_race():
    """Ask for season and round. Returns (race_id, race name) or None."""
    list_seasons()
    season = get_int("Season: ", 1950, 2100)
    view_calendar(season)
    round_no = get_int("\nRound number (0 to cancel): ", 0)
    if round_no == 0:
        return None
    row = db.fetch_one(
        "SELECT race_id, name FROM races WHERE season = %s AND round_no = %s",
        (season, round_no),
    )
    if row is None:
        print("  No such race.")
    return row


def add_race():
    heading("Add Race")
    season = get_int("Season (e.g. 2026): ", 1950, 2100)
    last_round = db.fetch_one("SELECT MAX(round_no) FROM races WHERE season = %s", (season,))[0]
    next_round = 1 if last_round is None else last_round + 1
    round_no = get_int(f"Round number (next free is {next_round}): ", 1, 30)
    name = get_text("Race name (e.g. Australian Grand Prix): ", 60)
    race_date = get_date("Race date (YYYY-MM-DD): ")
    print("\nWhere is the race held? (add the circuit first if it is new)")
    circuit_id = choose_circuit()
    if circuit_id is None:
        print("  Race not added.")
        return
    if db.execute(
        "INSERT INTO races (season, round_no, name, circuit_id, race_date) VALUES (%s, %s, %s, %s, %s)",
        (season, round_no, name, circuit_id, race_date),
    ) == 1:
        print(f"  {season} round {round_no}: {name} added.")


def update_race():
    heading("Update Race")
    race = choose_race()
    if race is None:
        return
    race_id = race[0]
    name, race_date, circuit_id = db.fetch_one(
        "SELECT name, race_date, circuit_id FROM races WHERE race_id = %s", (race_id,)
    )
    print("\nPress Enter to keep the current value.")
    name = get_text(f"Race name [{name}]: ", 60, allow_blank=True) or name
    race_date = get_date(f"Date [{race_date}]: ", allow_blank=True) or race_date
    if confirm("Change the circuit?"):
        circuit_id = choose_circuit() or circuit_id
    if db.execute(
        "UPDATE races SET name = %s, race_date = %s, circuit_id = %s WHERE race_id = %s",
        (name, race_date, circuit_id, race_id),
    ) >= 0:
        print("  Race updated.")


def delete_race():
    heading("Delete Race")
    race = choose_race()
    if race is None:
        return
    count = db.fetch_one("SELECT COUNT(*) FROM results WHERE race_id = %s", (race[0],))[0]
    if count > 0:
        print(f"  Warning: this race has {count} result(s); they will also be deleted.")
    if confirm(f"Delete '{race[1]}'?"):
        db.execute("DELETE FROM races WHERE race_id = %s", (race[0],))
        print("  Race deleted.")


def menu(role):
    while True:
        heading("Circuits & Races Menu")
        print("1. View race calendar")
        print("2. View circuits")
        print("3. Add race          (admin)")
        print("4. Update race       (admin)")
        print("5. Delete race       (admin)")
        print("6. Add circuit       (admin)")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        if choice in ("3", "4", "5", "6") and role != "admin":
            print("  Only an admin can do this.")
        elif choice == "1":
            view_calendar()
        elif choice == "2":
            view_circuits()
        elif choice == "3":
            add_race()
        elif choice == "4":
            update_race()
        elif choice == "5":
            delete_race()
        elif choice == "6":
            add_circuit()
        else:
            print("  Invalid choice.")
        pause()

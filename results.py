"""
results.py
----------
CRUD operations for race results.
Points are calculated automatically from the finishing position.
"""

import db
import config
import drivers
import races
from utils import heading, print_table, get_text, get_int, confirm, pause


def points_for(position):
    """Return championship points for a finishing position (1st = 25 ... 10th = 1)."""
    if 1 <= position <= len(config.POINTS_SYSTEM):
        return config.POINTS_SYSTEM[position - 1]
    return 0


def show_results(race_id, race_name):
    rows = db.fetch_all(
        """
        SELECT res.position, CONCAT(d.first_name, ' ', d.last_name), t.name,
               res.grid, res.points, res.status
        FROM results res
        JOIN drivers d ON d.driver_id = res.driver_id
        JOIN teams t   ON t.team_id   = res.team_id
        WHERE res.race_id = %s
        ORDER BY res.position
        """,
        (race_id,),
    )
    print(f"\nResults: {race_name}\n")
    print_table(["Pos", "Driver", "Team", "Grid", "Points", "Status"], rows)


def view_results():
    heading("View Race Results")
    race = races.choose_race()
    if race is not None:
        show_results(race[0], race[1])


def add_results():
    """Enter one or more results for a race."""
    heading("Enter Race Results")
    race = races.choose_race()
    if race is None:
        return
    race_id, race_name = race

    while True:
        show_results(race_id, race_name)
        print("\nWhich driver's result do you want to enter?")
        driver_id = drivers.choose_driver()
        if driver_id is None:
            print("  No driver selected.")
        else:
            save_new_result(race_id, driver_id)
        if not confirm("\nEnter another result for this race?"):
            break


def save_new_result(race_id, driver_id):
    # Has this driver already got a result in this race?
    if db.fetch_one(
        "SELECT result_id FROM results WHERE race_id = %s AND driver_id = %s",
        (race_id, driver_id),
    ):
        print("  This driver already has a result for this race. Use 'Update result'.")
        return

    team = db.fetch_one("SELECT team_id FROM drivers WHERE driver_id = %s", (driver_id,))
    if team[0] is None:
        print("  This driver has no team. Give them a team first (Drivers menu).")
        return

    position = get_int("Finishing position: ", 1, 30)
    taken = db.fetch_one(
        "SELECT result_id FROM results WHERE race_id = %s AND position = %s",
        (race_id, position),
    )
    if taken:
        print(f"  Position {position} is already taken in this race.")
        return
    grid = get_int("Starting grid position (0 = pit lane): ", 0, 30)
    status = get_text("Status (Enter = Finished, or e.g. Engine, Collision): ", 30,
                      allow_blank=True) or "Finished"

    if db.execute(
        """INSERT INTO results (race_id, driver_id, team_id, grid, position, points, status)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (race_id, driver_id, team[0], grid, position, points_for(position), status),
    ) == 1:
        print(f"  Saved: P{position}, {points_for(position)} points.")


def choose_result():
    """Pick a race, then a finishing position. Returns result_id or None."""
    race = races.choose_race()
    if race is None:
        return None
    show_results(race[0], race[1])
    position = get_int("\nPosition of the result to select (0 to cancel): ", 0)
    if position == 0:
        return None
    row = db.fetch_one(
        "SELECT result_id FROM results WHERE race_id = %s AND position = %s",
        (race[0], position),
    )
    if row is None:
        print("  No result at that position.")
        return None
    return row[0]


def update_result():
    heading("Update Race Result")
    result_id = choose_result()
    if result_id is None:
        return
    race_id, position, grid, status = db.fetch_one(
        "SELECT race_id, position, grid, status FROM results WHERE result_id = %s",
        (result_id,),
    )
    print("\nPress Enter to keep the current value.")
    new_pos = get_int(f"Position [{position}]: ", 1, 30, allow_blank=True) or position
    if new_pos != position and db.fetch_one(
        "SELECT result_id FROM results WHERE race_id = %s AND position = %s",
        (race_id, new_pos),
    ):
        print(f"  Position {new_pos} is already taken. Change that result first.")
        return
    new_grid = get_int(f"Grid [{grid}]: ", 0, 30, allow_blank=True)
    if new_grid is None:
        new_grid = grid
    status = get_text(f"Status [{status}]: ", 30, allow_blank=True) or status

    if db.execute(
        "UPDATE results SET position = %s, grid = %s, points = %s, status = %s WHERE result_id = %s",
        (new_pos, new_grid, points_for(new_pos), status, result_id),
    ) >= 0:
        print(f"  Result updated (points now {points_for(new_pos)}).")


def delete_result():
    heading("Delete Race Result")
    result_id = choose_result()
    if result_id is not None and confirm("Delete this result?"):
        db.execute("DELETE FROM results WHERE result_id = %s", (result_id,))
        print("  Result deleted.")


def menu(role):
    while True:
        heading("Race Results Menu")
        print("1. View results of a race")
        print("2. Enter results     (admin)")
        print("3. Update a result   (admin)")
        print("4. Delete a result   (admin)")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        if choice in ("2", "3", "4") and role != "admin":
            print("  Only an admin can do this.")
        elif choice == "1":
            view_results()
        elif choice == "2":
            add_results()
        elif choice == "3":
            update_result()
        elif choice == "4":
            delete_result()
        else:
            print("  Invalid choice.")
        pause()

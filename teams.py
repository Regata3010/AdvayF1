"""
teams.py
--------
CRUD operations for F1 teams (constructors).
"""

import db
from utils import heading, print_table, get_text, get_int, confirm, pause, make_ref


def view_teams():
    heading("All Teams")
    # LEFT JOIN so that teams with no drivers still appear (count = 0)
    rows = db.fetch_all(
        """
        SELECT t.team_id, t.name, t.nationality, COUNT(d.driver_id)
        FROM teams t LEFT JOIN drivers d ON d.team_id = t.team_id
        GROUP BY t.team_id, t.name, t.nationality
        ORDER BY t.name
        """
    )
    print_table(["ID", "Team", "Nationality", "Current drivers"], rows)


def choose_team(prompt="Enter team ID (0 to cancel): "):
    """Show all teams and let the user pick one. Returns team_id or None."""
    view_teams()
    team_id = get_int("\n" + prompt, 0)
    if team_id == 0:
        return None
    if db.fetch_one("SELECT team_id FROM teams WHERE team_id = %s", (team_id,)) is None:
        print("  No team with that ID.")
        return None
    return team_id


def add_team():
    heading("Add Team")
    name = get_text("Team name: ", 50)
    nationality = get_text("Nationality: ", 30)
    count = db.execute(
        "INSERT INTO teams (team_ref, name, nationality) VALUES (%s, %s, %s)",
        (make_ref(name), name, nationality),
    )
    if count == 1:
        print(f"  Team '{name}' added.")


def search_team():
    heading("Search Teams")
    word = get_text("Type part of the team name: ")
    rows = db.fetch_all(
        "SELECT team_id, name, nationality FROM teams WHERE name LIKE %s ORDER BY name",
        ("%" + word + "%",),
    )
    print_table(["ID", "Team", "Nationality"], rows)

    # Show the drivers of each team that was found
    for row in rows:
        drivers = db.fetch_all(
            "SELECT first_name, last_name FROM drivers WHERE team_id = %s", (row[0],)
        )
        names = ", ".join(d[0] + " " + d[1] for d in drivers) or "none"
        print(f"  {row[1]} drivers: {names}")


def update_team():
    team_id = choose_team("Enter ID of team to update (0 to cancel): ")
    if team_id is None:
        return
    name, nationality = db.fetch_one(
        "SELECT name, nationality FROM teams WHERE team_id = %s", (team_id,)
    )
    print("\nPress Enter to keep the current value.")
    new_name = get_text(f"Name [{name}]: ", 50, allow_blank=True) or name
    new_nat = get_text(f"Nationality [{nationality}]: ", 30, allow_blank=True) or nationality
    if db.execute(
        "UPDATE teams SET name = %s, nationality = %s WHERE team_id = %s",
        (new_name, new_nat, team_id),
    ) >= 0:
        print("  Team updated.")


def delete_team():
    team_id = choose_team("Enter ID of team to delete (0 to cancel): ")
    if team_id is None:
        return
    name = db.fetch_one("SELECT name FROM teams WHERE team_id = %s", (team_id,))[0]

    # A team that already has race results cannot be deleted,
    # otherwise past championship tables would become wrong.
    used = db.fetch_one("SELECT COUNT(*) FROM results WHERE team_id = %s", (team_id,))[0]
    if used > 0:
        print(f"  '{name}' has {used} race result(s) and cannot be deleted.")
        return
    if confirm(f"Delete '{name}'? Its drivers will be left without a team"):
        db.execute("DELETE FROM teams WHERE team_id = %s", (team_id,))
        print("  Team deleted.")


def menu(role):
    while True:
        heading("Teams Menu")
        print("1. View all teams")
        print("2. Search team")
        print("3. Add team          (admin)")
        print("4. Update team       (admin)")
        print("5. Delete team       (admin)")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        if choice in ("3", "4", "5") and role != "admin":
            print("  Only an admin can do this.")
        elif choice == "1":
            view_teams()
        elif choice == "2":
            search_team()
        elif choice == "3":
            add_team()
        elif choice == "4":
            update_team()
        elif choice == "5":
            delete_team()
        else:
            print("  Invalid choice.")
        pause()

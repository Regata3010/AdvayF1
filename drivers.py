"""
drivers.py
----------
CRUD operations for F1 drivers.
"""

import db
import teams
from utils import heading, print_table, get_text, get_int, get_date, confirm, pause, make_ref

HEADERS = ["ID", "Code", "Driver", "Nationality", "Born", "Team"]

# Common SELECT used by several screens (driver joined with their team)
SELECT_DRIVERS = """
    SELECT d.driver_id, d.code, CONCAT(d.first_name, ' ', d.last_name),
           d.nationality, d.dob, IFNULL(t.name, '-')
    FROM drivers d LEFT JOIN teams t ON d.team_id = t.team_id
"""


def view_drivers():
    heading("All Drivers")
    print("1. Current drivers only (have a team)")
    print("2. All drivers in the database")
    choice = input("Choice: ").strip()
    if choice == "1":
        rows = db.fetch_all(SELECT_DRIVERS + " WHERE d.team_id IS NOT NULL ORDER BY t.name, d.last_name")
    else:
        rows = db.fetch_all(SELECT_DRIVERS + " ORDER BY d.last_name")
    print()
    print_table(HEADERS, rows)


def search_driver():
    """Search by name or 3-letter code. Returns the list of rows found."""
    word = get_text("Type part of the driver's name or code: ")
    pattern = "%" + word + "%"
    rows = db.fetch_all(
        SELECT_DRIVERS
        + " WHERE d.first_name LIKE %s OR d.last_name LIKE %s OR d.code LIKE %s"
        + " ORDER BY d.last_name",
        (pattern, pattern, pattern),
    )
    print_table(HEADERS, rows)
    return rows


def choose_driver(prompt="Enter driver ID (0 to cancel): "):
    """Search for a driver and let the user pick one. Returns driver_id or None."""
    rows = search_driver()
    if len(rows) == 0:
        return None
    if len(rows) == 1:
        print(f"  Selected: {rows[0][2]}")
        return rows[0][0]
    driver_id = get_int("\n" + prompt, 0)
    for row in rows:
        if row[0] == driver_id:
            return driver_id
    return None


def get_code(prompt, allow_blank=False):
    """Read a 3-letter driver code such as VER or HAM."""
    while True:
        code = input(prompt).strip().upper()
        if code == "" and allow_blank:
            return None
        if len(code) == 3 and code.isalpha():
            return code
        print("  Code must be exactly 3 letters, e.g. VER")


def add_driver():
    heading("Add Driver")
    first = get_text("First name: ", 30)
    last = get_text("Last name: ", 30)
    code = get_code("3-letter code (e.g. VER): ")
    nationality = get_text("Nationality: ", 30)
    dob = get_date("Date of birth (YYYY-MM-DD): ")
    print("\nWhich team does the driver race for?")
    team_id = teams.choose_team("Enter team ID (0 = no team): ")

    count = db.execute(
        """INSERT INTO drivers (driver_ref, code, first_name, last_name, nationality, dob, team_id)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (make_ref(first + " " + last), code, first, last, nationality, dob, team_id),
    )
    if count == 1:
        print(f"  Driver {first} {last} added.")


def update_driver():
    heading("Update Driver")
    driver_id = choose_driver()
    if driver_id is None:
        return
    first, last, code, nat, dob, team_id = db.fetch_one(
        "SELECT first_name, last_name, code, nationality, dob, team_id FROM drivers WHERE driver_id = %s",
        (driver_id,),
    )
    print("\nPress Enter to keep the current value.")
    first = get_text(f"First name [{first}]: ", 30, allow_blank=True) or first
    last = get_text(f"Last name [{last}]: ", 30, allow_blank=True) or last
    code = get_code(f"Code [{code}]: ", allow_blank=True) or code
    nat = get_text(f"Nationality [{nat}]: ", 30, allow_blank=True) or nat
    dob = get_date(f"Date of birth [{dob}]: ", allow_blank=True) or dob

    if confirm("Change the driver's team (transfer)?"):
        team_id = teams.choose_team("Enter new team ID (0 = no team): ")

    if db.execute(
        """UPDATE drivers SET first_name = %s, last_name = %s, code = %s,
           nationality = %s, dob = %s, team_id = %s WHERE driver_id = %s""",
        (first, last, code, nat, dob, team_id, driver_id),
    ) >= 0:
        print("  Driver updated.")


def delete_driver():
    heading("Delete Driver")
    driver_id = choose_driver()
    if driver_id is None:
        return
    name = db.fetch_one(
        "SELECT CONCAT(first_name, ' ', last_name) FROM drivers WHERE driver_id = %s",
        (driver_id,),
    )[0]
    results = db.fetch_one("SELECT COUNT(*) FROM results WHERE driver_id = %s", (driver_id,))[0]
    if results > 0:
        print(f"  Warning: {name} has {results} race result(s); they will also be deleted.")
    if confirm(f"Delete {name}?"):
        db.execute("DELETE FROM drivers WHERE driver_id = %s", (driver_id,))
        print("  Driver deleted.")


def menu(role):
    while True:
        heading("Drivers Menu")
        print("1. View drivers")
        print("2. Search driver")
        print("3. Add driver        (admin)")
        print("4. Update / transfer driver (admin)")
        print("5. Delete driver     (admin)")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        if choice in ("3", "4", "5") and role != "admin":
            print("  Only an admin can do this.")
        elif choice == "1":
            view_drivers()
        elif choice == "2":
            heading("Search Drivers")
            search_driver()
        elif choice == "3":
            add_driver()
        elif choice == "4":
            update_driver()
        elif choice == "5":
            delete_driver()
        else:
            print("  Invalid choice.")
        pause()

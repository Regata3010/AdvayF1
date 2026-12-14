"""
main.py
-------
F1 Championship Management System
CBSE Class 12 Computer Science Project (Python + MySQL)

Run this file to start the program:   python main.py
"""

import db
import auth
import teams
import drivers
import races
import results
import reports
import import_data
import intro
from utils import heading, line, pause


def show_summary():
    """Show how many records are stored in each table."""
    counts = []
    for table in ("teams", "drivers", "circuits", "races", "results"):
        counts.append(f"{table}: {db.fetch_one('SELECT COUNT(*) FROM ' + table)[0]}")
    print("  Database -> " + " | ".join(counts))


def main_menu(username, role):
    while True:
        heading("F1 Championship Management System")
        print(f"  Logged in as {username} ({role})")
        show_summary()
        line()
        print("1. Teams")
        print("2. Drivers")
        print("3. Circuits & Races")
        print("4. Race Results")
        print("5. Standings, Reports & Predictor")
        print("6. User Accounts")
        print("7. Import real F1 data (admin)")
        print("8. What is Formula 1? (beginner's guide)")
        print("0. Logout and exit")
        choice = input("Choice: ").strip()

        if choice == "1":
            teams.menu(role)
        elif choice == "2":
            drivers.menu(role)
        elif choice == "3":
            races.menu(role)
        elif choice == "4":
            results.menu(role)
        elif choice == "5":
            reports.menu()
        elif choice == "6":
            auth.menu(username, role)
        elif choice == "7":
            if role == "admin":
                import_data.import_all()
            else:
                print("  Only an admin can do this.")
            pause()
        elif choice == "8":
            intro.show()
            pause()
        elif choice == "0":
            print("\n  Goodbye! Lights out and away we go... next time.\n")
            return
        else:
            print("  Invalid choice.")


def main():
    if not db.setup_database():
        return
    user = auth.login()
    if user is None:
        print("\n  Too many failed attempts. Program closed.")
        return

    # On a new computer the database starts empty: offer to load the real data
    if user[1] == "admin" and db.fetch_one("SELECT COUNT(*) FROM results")[0] == 0:
        print("\n  The database is empty.")
        import_data.import_all()
        pause()

    main_menu(user[0], user[1])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Program stopped by user.")

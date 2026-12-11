"""
auth.py
-------
Login screen and user-account management.
Two roles exist:
  admin  - can add, update and delete data
  viewer - can only view data and reports
"""

import db
from utils import heading, print_table, get_text, get_int, confirm, pause

MAX_ATTEMPTS = 3


def login():
    """
    Ask for username and password (3 attempts).
    Returns (username, role) on success, or None if all attempts fail.
    """
    heading("F1 Championship Management System - Login")
    for attempt in range(1, MAX_ATTEMPTS + 1):
        username = get_text("Username: ", 30)
        password = get_text("Password: ", 30)
        row = db.fetch_one(
            "SELECT username, role FROM users WHERE username = %s AND password = %s",
            (username, password),
        )
        if row is not None:
            print(f"\n  Welcome, {row[0]}! (role: {row[1]})")
            return row
        left = MAX_ATTEMPTS - attempt
        print(f"  Wrong username or password. {left} attempt(s) left.\n")
    return None


def view_users():
    heading("User Accounts")
    rows = db.fetch_all("SELECT user_id, username, role FROM users ORDER BY user_id")
    print_table(["ID", "Username", "Role"], rows)


def add_user():
    heading("Add User")
    username = get_text("New username: ", 30)
    password = get_text("Password: ", 30)
    role = ""
    while role not in ("admin", "viewer"):
        role = input("Role (admin/viewer): ").strip().lower()
    if db.execute(
        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
        (username, password, role),
    ) == 1:
        print(f"  User '{username}' created.")


def change_password(current_user):
    heading("Change My Password")
    old = get_text("Current password: ", 30)
    row = db.fetch_one(
        "SELECT user_id FROM users WHERE username = %s AND password = %s",
        (current_user, old),
    )
    if row is None:
        print("  Current password is wrong.")
        return
    new = get_text("New password: ", 30)
    again = get_text("Type new password again: ", 30)
    if new != again:
        print("  Passwords do not match.")
        return
    db.execute("UPDATE users SET password = %s WHERE user_id = %s", (new, row[0]))
    print("  Password changed.")


def delete_user(current_user):
    view_users()
    user_id = get_int("\nEnter ID of user to delete (0 to cancel): ", 0)
    if user_id == 0:
        return
    row = db.fetch_one("SELECT username FROM users WHERE user_id = %s", (user_id,))
    if row is None:
        print("  No user with that ID.")
    elif row[0] == current_user:
        print("  You cannot delete the account you are logged in with.")
    elif confirm(f"Delete user '{row[0]}'?"):
        db.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
        print("  User deleted.")


def menu(current_user, role):
    while True:
        heading("User Accounts Menu")
        print("1. View users")
        print("2. Add user          (admin)")
        print("3. Delete user       (admin)")
        print("4. Change my password")
        print("0. Back")
        choice = input("Choice: ").strip()

        if choice == "0":
            return
        if choice in ("2", "3") and role != "admin":
            print("  Only an admin can do this.")
        elif choice == "1":
            view_users()
        elif choice == "2":
            add_user()
        elif choice == "3":
            delete_user(current_user)
        elif choice == "4":
            change_password(current_user)
        else:
            print("  Invalid choice.")
        pause()

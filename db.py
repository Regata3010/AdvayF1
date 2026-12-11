"""
db.py
-----
Everything that talks directly to MySQL:
  * creating the database and its tables on first run
  * small helper functions to run SELECT / INSERT / UPDATE / DELETE queries

All queries use %s placeholders so user input is never pasted
directly into SQL (this protects against SQL injection).
"""

import mysql.connector
from mysql.connector import Error

import config

# ---------------------------------------------------------------------------
# Table definitions (CREATE TABLE statements)
# ---------------------------------------------------------------------------
TABLES = [
    """
    CREATE TABLE IF NOT EXISTS users (
        user_id   INT AUTO_INCREMENT PRIMARY KEY,
        username  VARCHAR(30) NOT NULL UNIQUE,
        password  VARCHAR(30) NOT NULL,
        role      VARCHAR(10) NOT NULL DEFAULT 'viewer'
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS teams (
        team_id     INT AUTO_INCREMENT PRIMARY KEY,
        team_ref    VARCHAR(40) NOT NULL UNIQUE,
        name        VARCHAR(50) NOT NULL,
        nationality VARCHAR(30)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS drivers (
        driver_id   INT AUTO_INCREMENT PRIMARY KEY,
        driver_ref  VARCHAR(40) NOT NULL UNIQUE,
        code        CHAR(3),
        first_name  VARCHAR(30) NOT NULL,
        last_name   VARCHAR(30) NOT NULL,
        nationality VARCHAR(30),
        dob         DATE,
        team_id     INT NULL,
        FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE SET NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS circuits (
        circuit_id  INT AUTO_INCREMENT PRIMARY KEY,
        circuit_ref VARCHAR(40) NOT NULL UNIQUE,
        name        VARCHAR(60) NOT NULL,
        location    VARCHAR(40),
        country     VARCHAR(40)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS races (
        race_id    INT AUTO_INCREMENT PRIMARY KEY,
        season     INT NOT NULL,
        round_no   INT NOT NULL,
        name       VARCHAR(60) NOT NULL,
        circuit_id INT NOT NULL,
        race_date  DATE,
        UNIQUE (season, round_no),
        FOREIGN KEY (circuit_id) REFERENCES circuits(circuit_id)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS results (
        result_id INT AUTO_INCREMENT PRIMARY KEY,
        race_id   INT NOT NULL,
        driver_id INT NOT NULL,
        team_id   INT NOT NULL,
        grid      INT,
        position  INT NOT NULL,
        points    DECIMAL(4,1) NOT NULL DEFAULT 0,
        status    VARCHAR(30) NOT NULL DEFAULT 'Finished',
        UNIQUE (race_id, driver_id),
        FOREIGN KEY (race_id)   REFERENCES races(race_id)     ON DELETE CASCADE,
        FOREIGN KEY (driver_id) REFERENCES drivers(driver_id) ON DELETE CASCADE,
        FOREIGN KEY (team_id)   REFERENCES teams(team_id)
    )
    """,
]


# ---------------------------------------------------------------------------
# Connections
# ---------------------------------------------------------------------------
def get_connection():
    """Open a connection to the project database."""
    return mysql.connector.connect(
        host=config.HOST,
        port=config.PORT,
        user=config.USER,
        password=config.PASSWORD,
        database=config.DATABASE,
    )


def setup_database():
    """
    Create the database and all tables if they do not exist yet,
    and add a default admin account the first time.
    Returns True if everything is ready, False if MySQL could not be reached.
    """
    try:
        con = mysql.connector.connect(
            host=config.HOST,
            port=config.PORT,
            user=config.USER,
            password=config.PASSWORD,
        )
    except Error as e:
        print("\n  Could not connect to MySQL.")
        print("  Check that the MySQL server is running and that the")
        print("  password in config.py is correct.")
        print("  Error:", e)
        return False

    cur = con.cursor()
    cur.execute("CREATE DATABASE IF NOT EXISTS " + config.DATABASE)
    cur.execute("USE " + config.DATABASE)
    for create_sql in TABLES:
        cur.execute(create_sql)

    # Default admin login, created only once
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            ("admin", "admin123", "admin"),
        )
        print("\n  First run: created login  username = admin  password = admin123")

    con.commit()
    cur.close()
    con.close()
    return True


# ---------------------------------------------------------------------------
# Query helpers
# ---------------------------------------------------------------------------
def fetch_all(sql, params=()):
    """Run a SELECT query and return all rows as a list of tuples."""
    con = get_connection()
    cur = con.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    con.close()
    return rows


def fetch_one(sql, params=()):
    """Run a SELECT query and return only the first row (or None)."""
    rows = fetch_all(sql, params)
    if len(rows) == 0:
        return None
    return rows[0]


def execute(sql, params=()):
    """
    Run an INSERT / UPDATE / DELETE query and save (commit) the change.
    Returns the number of rows affected, or -1 if MySQL rejected the query
    (for example a duplicate value or a broken foreign key).
    """
    con = get_connection()
    cur = con.cursor()
    try:
        cur.execute(sql, params)
        con.commit()
        count = cur.rowcount
    except Error as e:
        con.rollback()
        print("  Database error:", e.msg)
        count = -1
    cur.close()
    con.close()
    return count

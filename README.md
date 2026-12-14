# 🏎️ F1 Championship Management System
**CBSE Class 12 Computer Science (083) Project · Python + MySQL · Console application**

A menu-driven program to manage Formula 1 teams, drivers, circuits, races and race results,
with automatic championship standings, driver comparisons and a simple race predictor.
Comes with real F1 data from 2019–2025 (3,038 race results).

---

## ▶️ Quick demo (no typing commands)

1. Make sure **MySQL** is running.
2. Open the project folder and **double-click `Start Demo.command`**
   (on Windows: double-click `Start Demo (Windows).bat`).
3. Log in: username **`admin`**, password **`admin123`**.
4. Follow this order when presenting:

| Step | Press | What it shows |
|---|---|---|
| 1 | `8` | **What is Formula 1?** A 6-page beginner's guide (press Enter to turn pages) |
| 2 | `5` then `1`, type `2021`, then `n` | The famous 2021 championship: Verstappen vs Hamilton |
| 3 | `3`, type `2021`, `verstappen`, `hamilton` | Head-to-head between the two rivals |
| 4 | `5`, type `2025`, `24` | Predicting the last race of 2025 |
| 5 | `6`, type `2024` | How accurate the predictor is |
| 6 | `0` to go back, then `0` | Exit |

> **Setting up on another laptop?** Follow [`SETUP_NEW_LAPTOP.md`](SETUP_NEW_LAPTOP.md) step by step.
>
> First time on a new computer? The program sets itself up: it creates the
> database and offers to load the real F1 data after you log in.
> The only one-time step is creating the MySQL user (see step 3 below).

---

## How to run (with commands)

1. Make sure the **MySQL server** is running.
2. Install the connector (one time):
   ```bash
   pip install mysql-connector-python
   ```
3. Create a MySQL user for the app (run once in MySQL Workbench as root):
   ```sql
   CREATE USER 'f1app'@'localhost' IDENTIFIED BY 'f1pass123';
   GRANT ALL PRIVILEGES ON f1_manager.* TO 'f1app'@'localhost';
   FLUSH PRIVILEGES;
   ```
   These details are already in `config.py`. The app does not use the root account,
   and `f1app` can only access the `f1_manager` database.
4. Start the program:
   ```bash
   python main.py
   ```
5. Log in with **username `admin` / password `admin123`** (created automatically on first run).
6. If the database is empty, the program offers to load the real 2019–2025 data
   right after login (or choose **7. Import real F1 data** at any time).

The database `f1_manager` and all its tables are created automatically on the first run.

---

## Features

| Module | Create | Read | Update | Delete |
|---|---|---|---|---|
| Teams | Add team | View all, search (with drivers) | Edit name/nationality | Delete (blocked if team has results) |
| Drivers | Add driver | View current/all, search by name or code | Edit details, **transfer to another team** | Delete (also removes their results) |
| Circuits & Races | Add circuit, add race | Season calendar with winners, circuits list | Edit race | Delete race (also removes its results) |
| Race Results | Enter results (points auto-calculated) | View a race's results | Change position/grid/status | Delete result |
| Users | Add user | View users | Change password | Delete user |

**Reports:** Drivers' & Constructors' standings (exportable to CSV) · Head-to-head comparison ·
Driver career profile · Race predictor · Predictor accuracy test.

**Beginner's guide:** menu option **8** explains F1 (teams, drivers, race weekends,
points and championships) for people who have never watched it.

**Roles:** `admin` can change data. `viewer` can only view data and reports.

---

## Files

| File | Purpose |
|---|---|
| `SETUP_NEW_LAPTOP.md` | Step-by-step guide to set up the demo on another laptop |
| `Start Demo.command` | Mac: double-click to start the program |
| `Start Demo (Windows).bat` | Windows: double-click to start the program |
| `main.py` | Starts the program, main menu |
| `intro.py` | "What is Formula 1?" beginner's guide |
| `config.py` | MySQL login settings and points system |
| `db.py` | Creates database/tables, query helper functions |
| `utils.py` | Input validation and table printing |
| `auth.py` | Login and user accounts |
| `teams.py` | Teams CRUD |
| `drivers.py` | Drivers CRUD |
| `races.py` | Circuits and races CRUD |
| `results.py` | Race results CRUD, points calculation |
| `reports.py` | Standings, head-to-head, profile, predictor, CSV export |
| `import_data.py` | Imports real data from `data/*.csv` |
| `data/` | Real F1 data, 2019–2025 |
| `exports/` | CSV reports saved by the program (created automatically) |

---

## Database design (`f1_manager`)

**users**
| Column | Type | Key |
|---|---|---|
| user_id | INT AUTO_INCREMENT | PRIMARY KEY |
| username | VARCHAR(30) | UNIQUE, NOT NULL |
| password | VARCHAR(30) | NOT NULL |
| role | VARCHAR(10) | 'admin' or 'viewer' |

**teams**
| Column | Type | Key |
|---|---|---|
| team_id | INT AUTO_INCREMENT | PRIMARY KEY |
| team_ref | VARCHAR(40) | UNIQUE (used for importing) |
| name | VARCHAR(50) | NOT NULL |
| nationality | VARCHAR(30) | |

**drivers**
| Column | Type | Key |
|---|---|---|
| driver_id | INT AUTO_INCREMENT | PRIMARY KEY |
| driver_ref | VARCHAR(40) | UNIQUE |
| code | CHAR(3) | e.g. VER |
| first_name, last_name | VARCHAR(30) | NOT NULL |
| nationality | VARCHAR(30) | |
| dob | DATE | |
| team_id | INT | FOREIGN KEY → teams (ON DELETE SET NULL) |

**circuits**
| Column | Type | Key |
|---|---|---|
| circuit_id | INT AUTO_INCREMENT | PRIMARY KEY |
| circuit_ref | VARCHAR(40) | UNIQUE |
| name | VARCHAR(60) | NOT NULL |
| location, country | VARCHAR(40) | |

**races**
| Column | Type | Key |
|---|---|---|
| race_id | INT AUTO_INCREMENT | PRIMARY KEY |
| season, round_no | INT | UNIQUE together |
| name | VARCHAR(60) | NOT NULL |
| circuit_id | INT | FOREIGN KEY → circuits |
| race_date | DATE | |

**results**
| Column | Type | Key |
|---|---|---|
| result_id | INT AUTO_INCREMENT | PRIMARY KEY |
| race_id | INT | FOREIGN KEY → races (ON DELETE CASCADE) |
| driver_id | INT | FOREIGN KEY → drivers (ON DELETE CASCADE) |
| team_id | INT | FOREIGN KEY → teams |
| grid, position | INT | (race_id, driver_id) UNIQUE |
| points | DECIMAL(4,1) | |
| status | VARCHAR(30) | Finished, Engine, Collision... |

Relationships: a **team** has many **drivers**; a **circuit** hosts many **races**;
a **race** has many **results**; each result links one driver, one team and one race.
`results.team_id` is stored separately from `drivers.team_id` so that past results stay
correct after a driver changes team.

---

## How the race predictor works
For each driver, the program takes their **last 3 finishing positions before the race**
and calculates the average. Drivers are sorted from lowest (best) average to highest,
and the first 10 are the predicted top 10. Only earlier races are used, so the
predictor never "sees the future".

"Test predictor accuracy" runs this on every race of a season and compares it with a simple
rule: *the top 10 on the starting grid finish in the top 10*. Example (2024):
recent form 75.0%, starting grid 83.8%.

---

## Limitations
- Runs on one computer with a local MySQL server; no remote or multi-user access.
- Passwords are stored as plain text and checked directly (no hashing/encryption).
- Standings count Grand Prix points only; sprint race points are not stored, so totals
  for 2021+ are slightly lower than the official ones.
- Updating a result recalculates points from the position only, so bonus points
  (e.g. the fastest-lap point used in 2019–2024) are removed for edited results.
- The predictor only uses recent finishing positions, not qualifying, weather or car upgrades.
- Console interface only.

## Future scope
- Store sprint race results and fastest laps for exact official standings.
- Hash passwords (e.g. with `hashlib`).
- Tkinter GUI or a web interface.
- Improve the predictor using qualifying position, track history and weather.
- Charts of points progression using matplotlib.

## Bibliography
- NCERT, *Computer Science Textbook for Class XII*
- Python documentation: https://docs.python.org/3/
- MySQL Connector/Python documentation: https://dev.mysql.com/doc/connector-python/en/
- MySQL 9 Reference Manual: https://dev.mysql.com/doc/refman/9.1/en/
- F1 data: Jolpica F1 API (Ergast-compatible), https://github.com/jolpica/jolpica-f1

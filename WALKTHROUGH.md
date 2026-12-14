# Project Walkthrough: How and Why This Project Was Built

This document explains **every important decision** made while building the
F1 Championship Management System, in plain English. Read it before your viva:
if you understand everything here, you can answer almost any question about the project.

---

## Contents
1. [How the project idea came about](#1-how-the-project-idea-came-about)
2. [Choosing the technology](#2-choosing-the-technology)
3. [How the code is organised](#3-how-the-code-is-organised)
4. [Designing the database](#4-designing-the-database)
5. [File-by-file explanation](#5-file-by-file-explanation)
6. [Where the real F1 data came from](#6-where-the-real-f1-data-came-from)
7. [How the race predictor works](#7-how-the-race-predictor-works)
8. [Security decisions](#8-security-decisions)
9. [How the project was tested](#9-how-the-project-was-tested)
10. [Setting it up on a real computer](#10-setting-it-up-on-a-real-computer)
11. [Known limitations, and why they were accepted](#11-known-limitations-and-why-they-were-accepted)
12. [Likely viva questions and answers](#12-likely-viva-questions-and-answers)

---

## 1. How the project idea came about

**Starting point.** The original idea was a *machine learning* project: predicting which
F1 drivers would finish in the points, using libraries like pandas and scikit-learn.
A first version of that was built in a separate folder (`f1-race-predictor`).

**The turning point.** The CBSE Class 12 Computer Science requirements document said the
project must be:
- written in **Python connected to a MySQL database** using `mysql-connector-python`
- a practical application that shows **CRUD** (Create, Read, Update, Delete)
- around **500 lines** of well-commented, original code
- something the student can fully explain in a **viva**

The machine learning project did not fit: it had no database, no CRUD, and used libraries
outside the syllabus, which would be hard to defend in a viva.

**The decision.** Keep the F1 theme (because it is interesting and original) but change the
*type* of project to a **management system**, the kind CBSE expects. A small part of the ML
idea survived as a simple **race predictor** written in plain Python, so the project still has
a "smart" feature that can be fully explained.

**Why F1 instead of a library or billing system?** Most students submit library, hospital or
billing systems. An F1 system meets exactly the same requirements but is more original, and
the real data makes the output look impressive.

---

## 2. Choosing the technology

| Choice | Decision | Why |
|---|---|---|
| Language | Python 3 | Required by CBSE syllabus |
| Database | MySQL | Required by CBSE syllabus |
| Connector | `mysql-connector-python` | Named in the requirements document |
| Interface | **Console (text menus)** | Easier to explain in a viva than a Tkinter GUI; less code that is not about the actual logic |
| Extra libraries | **None** apart from the connector | Only built-in modules are used (`csv`, `os`, `datetime`), all within the syllabus |
| Programming style | Functions, not classes | Matches the Class 12 syllabus; each function does one clear job |

---

## 3. How the code is organised

Instead of one giant file, the program is split into **modules**, one per topic.
This is called *modular programming*.

```
main.py          <- starting point: login, then main menu
 |-- auth.py     <- login and user accounts
 |-- teams.py    <- teams CRUD
 |-- drivers.py  <- drivers CRUD
 |-- races.py    <- circuits and races CRUD
 |-- results.py  <- race results CRUD
 |-- reports.py  <- standings, comparisons, predictor
 |-- import_data.py <- loads real data from CSV files
 `-- intro.py    <- "What is Formula 1?" beginner's guide

db.py            <- the ONLY file that connects to MySQL
utils.py         <- input checking and table printing, used by everyone
config.py        <- settings (MySQL login, points system)
```

**Why this design?**
- **Easy to find things.** A bug in driver code? Look in `drivers.py`.
- **No repeated code.** Input checking is written once in `utils.py` and used everywhere.
  Database access is written once in `db.py`.
- **Easy to change settings.** The MySQL password and points system live in `config.py`,
  so you never have to edit the main code to change them.

**Every module has the same pattern:** a set of functions (`add_...`, `view_...`,
`update_...`, `delete_...`) and a `menu()` function that shows the options and calls them.
Once you understand one module, you understand them all.

---

## 4. Designing the database

### The six tables

| Table | Stores | Example row |
|---|---|---|
| `users` | Login accounts | admin / admin123 / admin |
| `teams` | Constructors | Red Bull, Austrian |
| `drivers` | Drivers | Max Verstappen, VER, Dutch, 1997-09-30, team = Red Bull |
| `circuits` | Tracks | Albert Park Grand Prix Circuit, Melbourne, Australia |
| `races` | Each Grand Prix | 2025, round 1, Australian Grand Prix, 2025-03-16 |
| `results` | One driver's result in one race | race 1, Norris, McLaren, grid 1, P1, 25 points, Finished |

### How they connect (relationships)

```
teams --< drivers          one team has many drivers
circuits --< races         one circuit hosts many races
races --< results >-- drivers
            |
            `---- teams
```
A **result** is the centre of everything: it links *one driver*, *one team* and *one race*.

### Key design decisions

**1. Every table has an `..._id` primary key with `AUTO_INCREMENT`.**
MySQL gives each row a unique number automatically, so we never have to invent IDs.

**2. Results store their own `team_id`, separate from the driver's team.**
This is the most important design decision. Drivers change teams (Hamilton moved from
Mercedes to Ferrari in 2025). If results only looked up the driver's *current* team,
all of Hamilton's old Mercedes wins would suddenly show as Ferrari wins. By saving the team
inside each result, history stays correct forever.

**3. Races are unique by `(season, round_no)`.**
There can only be one "2025, round 1". MySQL rejects a duplicate automatically.

**4. Results are unique by `(race_id, driver_id)`.**
A driver cannot have two results in the same race.

**5. The column is called `round_no`, not `round`.**
`ROUND` is the name of a MySQL function, so using it as a column name could cause confusion
or errors.

**6. Points are stored as `DECIMAL(4,1)`, not `INT`.**
Some races award half points (e.g. shortened races), such as 12.5 points.
`DECIMAL` stores these exactly, unlike `FLOAT` which can give rounding errors.

**7. `..._ref` columns (e.g. `team_ref = 'red_bull'`).**
These are short text keys used only when importing CSV data, so the import can match
"red_bull" in a CSV file to the correct `team_id` in MySQL. They are `UNIQUE`, which is also
how the import avoids creating duplicates.

### What happens when something is deleted (foreign key rules)

| If you delete a... | What happens | Why |
|---|---|---|
| **Race** | Its results are deleted too (`ON DELETE CASCADE`) | Results of a race that doesn't exist make no sense |
| **Driver** | Their results are deleted too (`CASCADE`) | Same reason. The program **warns** you first and shows how many results will go |
| **Team** with no results | Its drivers become "no team" (`ON DELETE SET NULL`) | The drivers still exist; they just need a new team |
| **Team** with results | **Blocked** | Deleting it would break past championship tables |
| **Circuit** with races | **Blocked** by MySQL | Races must have a circuit |

---

## 5. File-by-file explanation

### `config.py`
Holds the MySQL login details and the points system
`[25, 18, 15, 12, 10, 8, 6, 4, 2, 1]`. Keeping these here means changing the password or
the points rules never requires touching the main code.

### `db.py`: the database layer
- **`TABLES`**: a list of all `CREATE TABLE IF NOT EXISTS` statements.
  `IF NOT EXISTS` means running the program again never deletes or breaks existing tables.
- **`setup_database()`**: runs every time the program starts. It creates the database and
  tables if needed, and creates the default `admin` account **only the first time**
  (it checks whether the `users` table is empty). If MySQL can't be reached, it prints a
  friendly message instead of crashing.
- **`fetch_all()` / `fetch_one()`**: run a `SELECT` and return rows.
- **`execute()`**: runs `INSERT`/`UPDATE`/`DELETE`, then `commit()` to save the change.
  If MySQL rejects it (duplicate value, broken foreign key), it calls `rollback()`, prints
  the reason, and returns `-1` instead of crashing.

**Decision: open a fresh connection for each query.** This is slightly slower than keeping one
connection open, but much simpler to understand and impossible to leave in a broken state.
For a small local app, the speed difference doesn't matter.

### `utils.py`: helpers used everywhere
- **`print_table()`**: works out the widest value in each column and pads everything with
  `ljust()` so the output lines up neatly. Written by hand rather than using an outside library.
- **`get_int()`**: keeps asking until the user types a valid whole number within a range.
- **`get_text()`**: refuses empty text and text that is too long for the database column.
- **`get_date()`**: uses `datetime.strptime()` to check the date is real, so
  `2008-13-01` is rejected because month 13 doesn't exist.
- **`confirm()`**: a y/n question, used before every delete.
- **`allow_blank=True`**: used on update screens. Pressing Enter keeps the old value, so you
  don't have to retype everything to change one field.
- **`make_ref()`**: turns "Red Bull" into "red_bull" for the reference columns.

**Decision: validate input in Python before it reaches MySQL.** The user gets a clear message
("Code must be exactly 3 letters") instead of a confusing database error.

### `auth.py`: login and users
- **3 login attempts**, then the program closes.
- **Two roles:** `admin` can change data; `viewer` can only look. Every menu checks the role
  before running an add/update/delete option.
- **Change password** asks for the current password first and makes you type the new one twice.
- **You cannot delete the account you are logged in with**, so you can't lock yourself out.

### `teams.py`
- The team list uses a `LEFT JOIN` with `COUNT()` to show how many drivers each team has.
  A *LEFT* join is needed so teams with zero drivers still appear.
- Search uses `LIKE '%word%'` so typing "red" finds "Red Bull".
- Delete is blocked if the team has race results (see section 4).

### `drivers.py`
- **Driver codes** must be exactly 3 letters and are automatically turned to capitals.
- **"Transfer"** is part of update: the program asks whether to change the driver's team.
- **`choose_driver()`** lets you search by name or code. If only one driver matches,
  it selects them automatically, so you don't need to type their ID.
- **View drivers** has two options: current drivers only (those with a team), or everyone
  in the database (including retired drivers).

### `races.py`
- **Add race** suggests the next free round number for that season.
- **The calendar** shows the winner of each race using a **sub-query**: for each race, it looks
  up the driver whose `position = 1`. Future races simply show an empty winner.
- **`choose_race()`** asks for a season and round, the natural way to identify a Grand Prix.

### `results.py`
- **`points_for(position)`**: returns 25 for 1st place, down to 1 for 10th, and 0 otherwise.
  Points are **never typed by the user**; they are always calculated, so they can't be wrong.
- Before saving a result, the program checks three things:
  1. The driver doesn't already have a result in this race.
  2. The driver currently has a team (the result needs to record one).
  3. The finishing position isn't already taken by another driver.
- **Updating** a result recalculates the points from the new position.

### `reports.py`
- **Standings** use `GROUP BY` driver (or team) and `SUM(points)`.
  A neat trick: `SUM(position = 1)` counts wins, because in MySQL `position = 1` is
  `1` when true and `0` when false, so adding them up counts the wins.
  `GROUP_CONCAT(DISTINCT team)` shows "Red Bull / AlphaTauri" for a driver who switched mid-season.
- **CSV export** saves standings to the `exports/` folder using Python's `csv` module
  (file handling, which is part of the syllabus).
- **Head-to-head** only compares races where **both** drivers took part (otherwise a driver who
  missed races would look unfairly bad). The comparison is done in Python with dictionaries.
- **Driver profile** shows season-by-season stats from SQL, then calculates career totals in
  Python. **DNFs** (Did Not Finish) are counted using `is_finished()`: a driver "finished"
  if their status is `Finished`, `Lapped`, or starts with `+` (like `+1 Lap`).
- **Predictor**: see section 7.

### `import_data.py`
- Reads five CSV files with `csv.DictReader`, which gives each row as a dictionary like
  `{"name": "Red Bull", ...}`.
- Imports in a strict order: **teams -> drivers -> circuits -> races -> results**, because each
  table depends on the ones before it (a result needs the race, driver and team to exist first).
- After each step, it builds a **lookup dictionary** (e.g. `"red_bull" -> 3`) so the next
  step can turn CSV references into MySQL IDs.
- Uses **`INSERT IGNORE`**: rows that already exist are skipped, so importing twice never
  creates duplicates (tested: the second import added 0 rows).
- Uses **`executemany()`** to insert thousands of rows in one go instead of one at a time.
- **Which drivers are "current"?** Only drivers who took part in the most recent race keep a team.
  Retired drivers (like Vettel) are imported with no team, so the "current drivers" list is accurate.

### `intro.py`: the beginner's guide
- Explains F1 in 6 short pages: what F1 is, teams and drivers, a race weekend, the
  points system, the two championships, and the words used in the app (grid, podium, DNF...).
- **Why add it?** The audience (teachers, examiners) may know nothing about F1. Without
  the basics, screens like "Constructors' Championship" or "Status: +1 Lap" mean nothing.
- **Why one page at a time?** It is easy to present: press Enter, explain, press Enter.
  Typing `q` goes back to the menu at any point.
- The pages are stored in a **list of tuples** `(title, text)` and shown with a loop,
  so adding or changing a page means editing the list, not the code.

### `main.py`
- Calls `setup_database()`, then `login()`, then shows the main menu.
- **If the database is empty** after an admin logs in, it offers to import the real data
  straight away, so a fresh computer is ready for a demo with no extra steps.
- The main menu shows a live count of records in each table.
- Catches `KeyboardInterrupt` so pressing Ctrl+C exits politely instead of showing an error.

---

## 6. Where the real F1 data came from

- **Source:** the **Jolpica F1 API**, a free public database of F1 results. It is the
  replacement for the older Ergast API, which shut down.
- **What was downloaded:** every Grand Prix from **2019 to 2025**: 15 teams, 39 drivers,
  31 circuits, 152 races and 3,038 results.
- **How:** a separate one-time script downloaded the data and saved it as the five CSV files
  in `data/`. The project itself never goes online; it only reads those CSV files. This means
  the program works without internet, which matters in an exam room.
- **Why use real data?** The reports (standings, head-to-head, predictor) only become
  interesting with lots of data. Typing 3,000 results by hand would be impossible, and
  made-up data would make the predictor meaningless.
- **Check of accuracy:** the 2021 standings show Verstappen 388.5 and Hamilton 385.5. That is
  the real Grand Prix total (the official totals are a few points higher because they include
  sprint races, which are not in this data; see section 11).

---

## 7. How the race predictor works

### The idea
"A driver who has been finishing well recently will probably finish well again."

### The steps
1. Load every result from the database **once**, sorted from oldest race to newest.
2. For the race being predicted, go through the results **only up to that race**, keeping a
   list of each driver's **last 3 finishing positions**.
3. Work out each driver's **average** position. Lower is better.
4. Sort drivers by average. The first 10 are the predicted top 10.
5. A driver with no previous races gets an average of 99, which puts them at the back.

### Key decisions
- **Never use the future.** The predictor stops reading history at the race being predicted.
  This is checked by comparing `(season, round)` pairs. Python compares tuples item by item,
  so `(2024, 5) < (2025, 1)` is `True`. If it accidentally used the race's own result, it
  would always be "right", which would be cheating.
- **Why 3 races?** It's enough to show current form, but short enough to react when a team
  suddenly improves. It's stored as `FORM_RACES = 3`, so it is easy to change.
- **Load data once, then work in Python.** Testing a whole season means predicting 24 races.
  Sending hundreds of separate queries to MySQL would be slow, so one query loads everything
  and Python does the rest.

### Is it any good? (The accuracy test)
Option 6 in the reports menu runs the predictor on every race of a season and compares it
with a simple rule: **"the top 10 on the starting grid will finish in the top 10."**

| Season 2024 | Correct top-10 guesses | Accuracy |
|---|---|---|
| Recent form predictor | 180 / 240 | **75.0%** |
| Starting grid rule | 201 / 240 | **83.8%** |

**The grid rule wins, and that's fine.** The grid is only known after qualifying, on
Saturday. The predictor can be used days earlier, before the race weekend begins.
Comparing against a simple rule (a *baseline*) shows honest testing instead of just claiming
the predictor "works".

---

## 8. Security decisions

**1. `%s` placeholders in every query.** For example:
```python
db.fetch_one("SELECT ... WHERE username = %s AND password = %s", (username, password))
```
The connector inserts the values safely. If someone types `' OR '1'='1` as a password, it is
treated as plain text, not as SQL. This prevents **SQL injection**, a common hacking technique.

**2. A separate MySQL user (`f1app`) instead of `root`.**
The app logs in as `f1app`, which can only access the `f1_manager` database. Even if something
went wrong, the app could not damage the other databases on the computer. This follows the
*principle of least privilege*: give a program only the access it needs.

**3. Roles inside the app.** Viewers cannot change data.

**4. Accepted weakness:** app passwords are stored as plain text (see section 11).

---

## 9. How the project was tested

**A separate test database.** All testing was done on a **temporary MySQL server** (on a
different port, 3307) so the real database was never touched during development. It was shut
down afterwards.

**Automatic test runs.** Instead of typing every menu choice by hand, the inputs were written
in advance and fed into the program, so every feature could be repeated quickly and the same way
each time.

**What was tested, and the result:**

| Test | Result |
|---|---|
| First run creates database, tables and admin account | Pass |
| Import of 3,038 real results | Pass |
| Importing a second time adds 0 duplicates | Pass |
| Add / search / update / delete: teams, drivers, circuits, races, results, users | Pass |
| Invalid driver code (`ab1`) rejected | Pass |
| Impossible date (`2008-13-01`) rejected | Pass |
| Two drivers in the same finishing position rejected | Pass |
| Deleting a team that has results is blocked | Pass |
| Points recalculated after changing a result (P1 -> P2 gives 25 -> 18) | Pass |
| 2021 standings match real Grand Prix totals | Pass |
| Predictor works for past races (with accuracy) and future races (no results yet) | Pass |
| Viewer account blocked from admin options | Pass |
| 3 wrong logins close the program | Pass |
| Standings exported to CSV file | Pass |

---

## 10. Setting it up on a real computer

Two real-world problems came up when moving from the test server to the actual laptop.
Both are worth knowing in case they happen again (for example, on your brother's computer).

**Problem 1: unknown root password.** MySQL Workbench opened without asking for a password
because it had saved it in the Mac Keychain.
**Fix:** create a dedicated user from Workbench instead:
```sql
CREATE USER 'f1app'@'localhost' IDENTIFIED BY 'f1pass123';
GRANT ALL PRIVILEGES ON f1_manager.* TO 'f1app'@'localhost';
FLUSH PRIVILEGES;
```
This turned out to be the better design anyway (see section 8).

**Problem 2: `ModuleNotFoundError: No module named 'mysql'`.**
The Mac had **two Pythons**: the standard one and Anaconda's (shown by `(base)` in Terminal).
The connector had only been installed into the standard one.
**Fix:** install it into whichever Python actually runs the program:
```bash
python3 -m pip install mysql-connector-python
```
Using `python3 -m pip` (rather than plain `pip`) guarantees the package goes into the same
Python that `python3` runs.

### Making the demo easy: double-click launchers
The person presenting should not have to type terminal commands, so two launcher files
were added:
- **`Start Demo.command`** (Mac): a small shell script. It moves into the project folder,
  looks for a Python that already has `mysql-connector-python` (trying the usual places,
  including Anaconda), installs the connector once if none has it, then runs `main.py`.
  At the end it waits for Enter so the window doesn't vanish before you can read it.
- **`Start Demo (Windows).bat`**: the same idea for Windows school computers.

This also solves the "two Pythons" problem above automatically.

---

## 11. Known limitations, and why they were accepted

| Limitation | Why it was accepted |
|---|---|
| Runs on one computer only (local MySQL) | Matches the CBSE scope; cloud hosting is beyond the syllabus |
| Passwords stored as plain text | Keeps login code simple and explainable; hashing is listed as future scope |
| Sprint race points not included | The data source used gives Grand Prix results only; standings say so on screen |
| Editing a result recalculates points from position only | Keeps points automatic and consistent; the rare bonus point (fastest lap, 2019-2024) is lost on edited results |
| Predictor only uses recent finishes | Keeps it simple enough to explain fully; still gets 75% right |
| No option to delete a circuit | Circuits are permanent reference data and are protected by races that use them |
| Console interface only | A deliberate choice (section 2) |

**Future scope:** password hashing with `hashlib`, sprint races, a Tkinter GUI, charts of
points progression with matplotlib, and a smarter predictor using qualifying and weather.

---

## 12. Likely viva questions and answers

**Q: Why did you choose F1?**
It's an original topic compared with library or billing systems, it has real public data, and
it needs all the CRUD operations plus interesting reports.

**Q: What is a primary key? A foreign key?**
A primary key uniquely identifies each row (e.g. `driver_id`). A foreign key is a column that
refers to the primary key of another table (e.g. `drivers.team_id` -> `teams.team_id`), which
links the tables together and stops invalid links.

**Q: What is the difference between `CASCADE` and `SET NULL`?**
When the parent row is deleted, `CASCADE` deletes the child rows too (deleting a race deletes
its results); `SET NULL` keeps the child rows but empties the link (deleting a team leaves its
drivers with no team).

**Q: Why does the results table have its own `team_id`?**
Because drivers change teams. Storing the team in each result keeps past results correct.

**Q: What does `commit()` do? What about `rollback()`?**
`commit()` permanently saves changes to the database. `rollback()` cancels changes from a
failed query so the database isn't left half-updated.

**Q: What is SQL injection and how did you prevent it?**
It's when a user types SQL code into an input to trick the database. Using `%s` placeholders
makes the connector treat input as data, never as SQL.

**Q: Why `LEFT JOIN` instead of `JOIN` in the teams list?**
A normal `JOIN` would hide teams with no drivers. `LEFT JOIN` keeps every team and shows a count of 0.

**Q: How does `SUM(position = 1)` count wins?**
`position = 1` gives 1 if true and 0 if false, so adding them up counts the wins.

**Q: What is `INSERT IGNORE`?**
It inserts rows, but silently skips any row that would break a `UNIQUE` rule. That's why
importing twice doesn't create duplicates.

**Q: How does the predictor avoid "seeing the future"?**
It only reads results from races before the one being predicted, using `(season, round)`
comparisons.

**Q: Why is the predictor less accurate than the grid?**
The grid already includes qualifying pace from the same weekend. The predictor works before
qualifying, so it has less information, but it can be used earlier.

**Q: Why use modules instead of one file?**
Each file has one job, code isn't repeated, and it is easier to find and fix problems.

**Q: How do you handle wrong input?**
Helper functions in `utils.py` keep asking until the input is valid: numbers in range,
non-empty text, real dates, 3-letter codes.

**Q: What happens if MySQL is not running?**
`setup_database()` catches the connection error and shows a friendly message explaining what
to check, instead of crashing.

**Q: Where does the data come from?**
The Jolpica F1 API, downloaded once into CSV files. The program reads the CSV files using
Python's `csv` module, so it works offline.

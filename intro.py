"""
intro.py
--------
A short beginner's guide to Formula 1, shown one page at a time,
so that someone who has never watched F1 can understand the app.
"""

from utils import heading

# Each page is (title, text). Press Enter to move to the next page.
PAGES = [
    ("What is Formula 1?", """
  Formula 1 (F1) is the fastest and most famous car racing series in the
  world. The cars are single-seaters with open wheels and can go faster
  than 350 km/h.

  Every year there is a SEASON of about 24 races held in countries all
  around the world. Each race is called a GRAND PRIX (French for
  "great prize"), for example the British Grand Prix or the
  Abu Dhabi Grand Prix.
"""),
    ("Teams and Drivers", """
  * A TEAM (also called a CONSTRUCTOR) designs and builds its own car.
    Famous teams: Ferrari, Mercedes, Red Bull and McLaren.

  * Every team has 2 DRIVERS, so about 20 cars start each race.
    (From 2026 there are 11 teams and 22 drivers.)

  * Each driver has a 3-letter code shown on TV, like
    VER = Max Verstappen, HAM = Lewis Hamilton, NOR = Lando Norris.

  * Drivers can move to a different team between seasons, just like
    football players. Example: Lewis Hamilton moved from Mercedes to
    Ferrari in 2025.
"""),
    ("A Grand Prix Weekend", """
  FRIDAY    - PRACTICE: drivers learn the track and test their cars.

  SATURDAY  - QUALIFYING: each driver tries to set the fastest single lap.
              The fastest driver starts the race at the front. This is
              called POLE POSITION. The starting order is called the GRID.

  SUNDAY    - THE RACE: about 300 km, taking around 1.5 to 2 hours.
              Drivers stop in the PIT LANE to change tyres.
              The first car to finish all the laps wins!
"""),
    ("The Points System", """
  Only the top 10 finishers score points:

      Position :  1st 2nd 3rd 4th 5th 6th 7th 8th 9th 10th
      Points   :   25  18  15  12  10   8   6   4   2   1

  Finishing 11th or lower gives 0 points.
  Finishing in the top 3 means standing on the PODIUM to collect a trophy.

  This app calculates points automatically from the finishing position.
"""),
    ("The Two Championships", """
  Points from every race are added up across the whole season.

  1. DRIVERS' CHAMPIONSHIP
     The driver with the most points at the end of the season becomes
     the World Champion.

  2. CONSTRUCTORS' CHAMPIONSHIP
     A team's points = the points of BOTH its drivers added together.
     The team with the most points wins.

  You can see both tables in this app:
  Main menu -> 5. Standings, Reports & Predictor
"""),
    ("Words You Will See in This App", """
  GRID      - the starting position of a driver (1 = front of the race)
  POSITION  - where the driver finished
  PODIUM    - finishing 1st, 2nd or 3rd
  POLE      - starting 1st on the grid
  DNF       - "Did Not Finish": the car broke down or crashed
  STATUS    - how the race ended: Finished, +1 Lap (finished, but one lap
              behind the winner), Engine, Collision, and so on
  SEASON    - one year of racing (for example 2025)
  ROUND     - the race number in a season (round 1 = first race)
"""),
]


def show():
    """Show the beginner's guide one page at a time."""
    total = len(PAGES)
    for number in range(total):
        title, text = PAGES[number]
        heading(f"F1 for Beginners  ({number + 1}/{total})  {title}")
        print(text)
        if number < total - 1:
            answer = input("Press Enter for the next page (or q to go back to the menu): ")
            if answer.strip().lower() == "q":
                return
    print("  That's it! You now know enough F1 to use this app.")

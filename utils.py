"""
utils.py
--------
Helper functions used by every module:
  * printing headings and tables neatly on the console
  * reading and validating user input (numbers, text, dates, yes/no)
"""

from datetime import datetime

WIDTH = 78   # width of the console screen we design for


def line(char="-"):
    """Print a horizontal line."""
    print(char * WIDTH)


def heading(title):
    """Print a boxed heading for a screen."""
    print()
    line("=")
    print(title.upper().center(WIDTH))
    line("=")


def pause():
    """Wait for the user before going back to a menu."""
    input("\nPress Enter to continue...")


def print_table(headers, rows):
    """
    Print rows of data as a neat text table.
    headers : list of column titles
    rows    : list of tuples/lists (one per row)
    """
    if len(rows) == 0:
        print("  (no records found)")
        return

    # Width of each column = longest value in that column
    widths = []
    for i in range(len(headers)):
        longest = len(str(headers[i]))
        for row in rows:
            value = "" if row[i] is None else str(row[i])
            if len(value) > longest:
                longest = len(value)
        widths.append(longest)

    def format_row(values):
        cells = []
        for i in range(len(values)):
            value = "" if values[i] is None else str(values[i])
            cells.append(value.ljust(widths[i]))
        return " | ".join(cells)

    header_text = format_row(headers)
    print(header_text)
    print("-" * len(header_text))
    for row in rows:
        print(format_row(row))
    print(f"\n  {len(rows)} record(s)")


def get_int(prompt, min_val=None, max_val=None, allow_blank=False):
    """
    Keep asking until the user types a valid whole number.
    If allow_blank is True, pressing Enter returns None
    (used in 'update' screens to keep the old value).
    """
    while True:
        text = input(prompt).strip()
        if text == "" and allow_blank:
            return None
        if not text.lstrip("-").isdigit():
            print("  Please enter a whole number.")
            continue
        number = int(text)
        if min_val is not None and number < min_val:
            print(f"  Number must be at least {min_val}.")
        elif max_val is not None and number > max_val:
            print(f"  Number must be at most {max_val}.")
        else:
            return number


def get_text(prompt, max_len=50, allow_blank=False):
    """Read a non-empty piece of text no longer than max_len characters."""
    while True:
        text = input(prompt).strip()
        if text == "":
            if allow_blank:
                return None
            print("  This field cannot be empty.")
        elif len(text) > max_len:
            print(f"  Too long - maximum {max_len} characters.")
        else:
            return text


def get_date(prompt, allow_blank=False):
    """Read a date in YYYY-MM-DD format and return it as a string."""
    while True:
        text = input(prompt).strip()
        if text == "" and allow_blank:
            return None
        try:
            datetime.strptime(text, "%Y-%m-%d")   # raises ValueError if invalid
            return text
        except ValueError:
            print("  Invalid date. Use the format YYYY-MM-DD, e.g. 2025-03-16")


def confirm(prompt):
    """Ask a yes/no question. Returns True for yes."""
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("  Please type y or n.")


def make_ref(text):
    """
    Turn a name into a short reference key, e.g. 'Red Bull' -> 'red_bull'.
    The reference is used to match records when importing CSV data.
    """
    return text.strip().lower().replace(" ", "_")

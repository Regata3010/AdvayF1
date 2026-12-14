#!/bin/bash
# ------------------------------------------------------------
#  F1 Championship Management System - Mac launcher
#  Just DOUBLE-CLICK this file to start the program.
# ------------------------------------------------------------

cd "$(dirname "$0")"      # go to the project folder
clear

# Find a Python that has the MySQL connector installed
PYTHON=""
for p in python3 /opt/anaconda3/bin/python3 /usr/local/bin/python3 \
         /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
         /opt/homebrew/bin/python3 /usr/bin/python3; do
    if command -v "$p" >/dev/null 2>&1 && "$p" -c "import mysql.connector" 2>/dev/null; then
        PYTHON="$p"
        break
    fi
done

# None found: install the connector once
if [ -z "$PYTHON" ]; then
    echo "Setting up for the first time, please wait..."
    python3 -m pip install --quiet mysql-connector-python && PYTHON="python3"
fi

if [ -z "$PYTHON" ]; then
    echo "Could not set up Python. Ask for help, then try again."
else
    "$PYTHON" main.py
fi

echo
read -p "Press Enter to close this window..."

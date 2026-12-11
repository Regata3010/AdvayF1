"""
config.py
---------
MySQL connection settings for the F1 Championship Management System.
Uses a dedicated MySQL user 'f1app' that can only access the f1_manager database.
"""

HOST = "localhost"
PORT = 3306
USER = "f1app"
PASSWORD = "f1pass123"
DATABASE = "f1_manager"

# Points awarded for finishing positions 1st to 10th (current F1 system)
POINTS_SYSTEM = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

import os
import sqlite3
from datetime import datetime

# Get the absolute path to the instance directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'deceptive_shield', 'instance')

# Ensure instance directory exists
os.makedirs(INSTANCE_DIR, exist_ok=True)

# Path to the SQLite database
db_path = os.path.join(INSTANCE_DIR, 'attack_logs.db')

# Delete existing database if it exists
if os.path.exists(db_path):
    os.remove(db_path)
    print(f"Removed existing database: {db_path}")

# Create a connection to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create the attack_logs table
cursor.execute('''
CREATE TABLE attack_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip_address TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    endpoint TEXT NOT NULL,
    input_data TEXT,
    user_agent TEXT,
    risk_score FLOAT DEFAULT 0.0
)
''')

# Create the ip_stats table
cursor.execute('''
CREATE TABLE ip_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip_address TEXT UNIQUE NOT NULL,
    first_seen TIMESTAMP NOT NULL,
    last_seen TIMESTAMP NOT NULL,
    login_attempts INTEGER DEFAULT 0,
    sql_attempts INTEGER DEFAULT 0,
    admin_visits INTEGER DEFAULT 0,
    risk_score FLOAT DEFAULT 0.0
)
''')

# Create the admin_users table
cursor.execute('''
CREATE TABLE admin_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP NOT NULL
)
''')

# Commit changes and close the connection
conn.commit()
conn.close()

print(f"Database initialized: {db_path}")
print("Tables created: attack_logs, ip_stats, admin_users")
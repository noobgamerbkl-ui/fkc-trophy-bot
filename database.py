import sqlite3
from datetime import datetime

DB_NAME = "achievements.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_name TEXT NOT NULL,
            achievement TEXT NOT NULL,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_achievement(user_id, user_name, achievement):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO achievements (user_id, user_name, achievement) VALUES (?, ?, ?)', (user_id, user_name, achievement))
    conn.commit()
    conn.close()

def remove_achievement(user_id, achievement):
    # Removes the most recent matching achievement for that user to avoid ambiguity if possible, 
    # or just by matching name. User asked for "remove achievement name". 
    # If there are duplicates, we might remove one.
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # Delete one entry matching user_id and achievement
    cursor.execute('DELETE FROM achievements WHERE id IN (SELECT id FROM achievements WHERE user_id = ? AND achievement = ? LIMIT 1)', (user_id, achievement))
    rows_deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_deleted > 0

def get_user_achievements(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT achievement, date_added FROM achievements WHERE user_id = ?', (user_id,))
    achievements = cursor.fetchall()
    conn.close()
    return achievements

def get_all_achievements_stats():
    # Optional helper if needed later
    pass

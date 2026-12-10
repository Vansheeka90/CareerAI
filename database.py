import json
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_FOLDER = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_FOLDER, "careerai.db")


def get_connection():
    os.makedirs(DB_FOLDER, exist_ok=True)

    print("DATABASE USED:", DB_PATH)  # ADD THIS LINE

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn

# CREATE DATABASE TABLES
def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            input_data TEXT NOT NULL,
            prediction TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE
        )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_preferences (
        user_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        states TEXT NOT NULL DEFAULT '[]',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id)
            ON DELETE CASCADE
    )
""")

    

    conn.commit()
    conn.close()


# REGISTER USER
def register_user(name, email, password):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        hashed_password = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
        """, (name, email.lower(), hashed_password))

        conn.commit()
        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Email already registered."

    finally:
        conn.close()


# LOGIN USER
def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT * FROM users
            WHERE email = ?
        """, (email.lower(),))

        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            return {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }

        return None

    finally:
        conn.close()


# SAVE PREDICTION
def save_prediction(user_id, input_data, prediction):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO predictions (user_id, input_data, prediction)
            VALUES (?, ?, ?)
        """, (user_id, input_data, prediction))

        conn.commit()

    finally:
        conn.close()


# GET USER'S OWN HISTORY
def get_prediction_history(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT * FROM predictions
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()

# GET ALL USERS' PREDICTION HISTORY (ADMIN)
def get_all_predictions():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                p.*,
                u.name AS user_name,
                u.email AS user_email
            FROM predictions p
            LEFT JOIN users u
                ON p.user_id = u.id
            ORDER BY p.created_at DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()

        # CHANGE USER PASSWORD
def change_user_password(user_id, current_password, new_password):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT password FROM users
            WHERE id = ?
        """, (user_id,))

        user = cursor.fetchone()

        if not user:
            return False, "User not found."

        if not check_password_hash(user["password"], current_password):
            return False, "Current password is incorrect."

        hashed_password = generate_password_hash(new_password)

        cursor.execute("""
            UPDATE users
            SET password = ?
            WHERE id = ?
        """, (hashed_password, user_id))

        conn.commit()

        return True, "Password changed successfully."

    finally:
        conn.close()

# GET USER PROFILE
def get_user_profile(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, name, email, created_at
            FROM users
            WHERE id = ?
        """, (user_id,))

        user = cursor.fetchone()
        return dict(user) if user else None

    finally:
        conn.close()

        # SAVE USER PREFERENCES
def save_user_preferences(user_id, name, email, states):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO user_preferences
                (user_id, name, email, states)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET
                name = excluded.name,
                email = excluded.email,
                states = excluded.states,
                updated_at = CURRENT_TIMESTAMP
        """, (user_id, name, email, json.dumps(states)))

        conn.commit()

    finally:
        conn.close()


# GET USER PREFERENCES
def get_user_preferences(user_id):
    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT name, email, states
            FROM user_preferences
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        if not row:
            return None

        return {
            "name": row["name"],
            "email": row["email"],
            "states": json.loads(row["states"])
        }

    finally:
        conn.close()

    # GET ALL USERS WITH THEIR PREDICTION COUNTS
def get_users_overview():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                u.id,
                u.name,
                u.email,
                u.created_at,
                COUNT(p.id) AS predictions,
                MAX(p.created_at) AS last_prediction

            FROM users u

            LEFT JOIN predictions p
                ON u.id = p.user_id

            GROUP BY u.id

            ORDER BY u.created_at DESC
        """)

        rows = cursor.fetchall()

        users = []

        for row in rows:
            users.append({
                "id": row["id"],
                "name": row["name"],
                "email": row["email"],
                "joined": row["created_at"],
                "predictions": row["predictions"],
                "last_prediction": row["last_prediction"]
            })

        return users

    finally:
        conn.close()
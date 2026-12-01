import sqlite3
from pathlib import Path

# Store the database in the main project folder.
DB_NAME = Path(__file__).resolve().parent / "driveshare.db"


# Establish a connection to the SQLite database.
def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Create all tables required by the DriveShare application.
def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Store registered users and their account balances in dollars.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password TEXT NOT NULL,
            balance INTEGER NOT NULL DEFAULT 1000
                CHECK (balance >= 0),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Store three security questions for password recovery.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS security_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            question_number INTEGER NOT NULL
                CHECK (question_number BETWEEN 1 AND 3),
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            UNIQUE (user_id, question_number),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Store vehicles listed by car owners.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            make TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            mileage INTEGER NOT NULL CHECK (mileage >= 0),
            location TEXT NOT NULL,
            price_per_day INTEGER NOT NULL
                CHECK (price_per_day > 0),
            available_from TEXT NOT NULL,
            available_until TEXT NOT NULL,
            description TEXT,
            transmission TEXT,
            status TEXT DEFAULT 'Active',
            CHECK (available_until > available_from),
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)

    # Store rental reservations and their status.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            car_id INTEGER NOT NULL,
            renter_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total_price INTEGER NOT NULL
                CHECK (total_price > 0),
            status TEXT DEFAULT 'Pending',
            payment_status TEXT DEFAULT 'Unpaid',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            CHECK (end_date > start_date),
            FOREIGN KEY (car_id) REFERENCES cars(id),
            FOREIGN KEY (renter_id) REFERENCES users(id)
        )
    """)

    # Record simulated payment transactions.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL UNIQUE,
            renter_id INTEGER NOT NULL,
            owner_id INTEGER NOT NULL,
            amount INTEGER NOT NULL CHECK (amount > 0),
            status TEXT DEFAULT 'Completed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (booking_id) REFERENCES bookings(id),
            FOREIGN KEY (renter_id) REFERENCES users(id),
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)

    # Store messages exchanged between users.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES users(id),
            FOREIGN KEY (receiver_id) REFERENCES users(id)
        )
    """)

    # Store booking, payment, and watchlist notifications.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Store cars watched by renters and their preferences.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            car_id INTEGER NOT NULL,
            target_price INTEGER,
            desired_start_date TEXT,
            desired_end_date TEXT,
            notify_availability INTEGER DEFAULT 1,
            UNIQUE (user_id, car_id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (car_id) REFERENCES cars(id)
        )
    """)

    # Store reviews written by owners and renters.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            reviewer_id INTEGER NOT NULL,
            reviewed_user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL
                CHECK (rating BETWEEN 1 AND 5),
            comment TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (booking_id, reviewer_id),
            FOREIGN KEY (booking_id) REFERENCES bookings(id),
            FOREIGN KEY (reviewer_id) REFERENCES users(id),
            FOREIGN KEY (reviewed_user_id) REFERENCES users(id)
        )
    """)

    # Save the changes and close the database connection.
    conn.commit()
    conn.close()

    print("DriveShare database initialized successfully!")


# Allow the database to be initialized directly for testing.
if __name__ == "__main__":
    initialize_database()
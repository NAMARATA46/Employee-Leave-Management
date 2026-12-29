import sqlite3


def get_db_connection():
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    return connection


def create_table():

    connection = get_db_connection()

    # Employee leave applications
    connection.execute("""
        CREATE TABLE IF NOT EXISTS leave_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            total_days INTEGER DEFAULT 1
        )
    """)

    columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(leave_applications)"
        ).fetchall()
    ]

    if "total_days" not in columns:
        connection.execute("""
            ALTER TABLE leave_applications
            ADD COLUMN total_days INTEGER DEFAULT 1
        """)

    connection.execute("""
        UPDATE leave_applications
        SET total_days = CAST(
            julianday(end_date) - julianday(start_date) AS INTEGER
        ) + 1
        WHERE total_days = 1
    """)

    # Employee accounts
    connection.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL UNIQUE,
            leave_balance INTEGER NOT NULL DEFAULT 20,
            email TEXT,
            password TEXT
        )
    """)

    employee_columns = [
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(employees)"
        ).fetchall()
    ]

    if "email" not in employee_columns:
        connection.execute("""
            ALTER TABLE employees ADD COLUMN email TEXT
        """)

    if "password" not in employee_columns:
        connection.execute("""
            ALTER TABLE employees ADD COLUMN password TEXT
        """)

    connection.execute("""
        INSERT OR IGNORE INTO employees (employee_name)
        SELECT DISTINCT employee_name
        FROM leave_applications
    """)

    # Separate HR login accounts
    connection.execute("""
        CREATE TABLE IF NOT EXISTS hr_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hr_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_table()
    print("Employee and HR database tables created successfully!")

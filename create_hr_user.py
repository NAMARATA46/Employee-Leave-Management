from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db_connection

print("=== Create HR Account ===")

hr_name = input("Enter HR name: ").strip()
email = input("Enter HR email: ").strip().lower()
password = getpass("Enter HR password (minimum 8 characters): ")
confirm_password = getpass("Confirm HR password: ")

if not hr_name or not email:
    print("Name and email are required.")
elif len(password) < 8:
    print("Password must contain at least 8 characters.")
elif password != confirm_password:
    print("Passwords do not match.")
else:
    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO hr_users (hr_name, email, password)
            VALUES (?, ?, ?)
            """,
            (hr_name, email, generate_password_hash(password))
        )

        connection.commit()
        print("HR account created successfully!")

    except Exception as error:
        print("Could not create HR account:", error)

    finally:
        connection.close()

import mysql.connector
from db_config import DB_CONFIG

def view_students():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        query = "SELECT * FROM students"
        cursor.execute(query)

        rows = cursor.fetchall()

        if not rows:
            print("⚠️ No students found.")
            return

        print("\n📋 Student Records:")
        print("-" * 80)
        for row in rows:
            print(f"ID: {row[0]} | Roll: {row[1]} | Name: {row[2]} | Class: {row[3]} | Email: {row[4]} | Phone: {row[5]} | Address: {row[6]}")
        print("-" * 80)

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")

    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# Example usage
view_students()

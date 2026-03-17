import MySQLdb
import sys

def setup_db():
    try:
        # Connect to MySQL (without specifying DB)
        conn = MySQLdb.connect(
            host="localhost",
            user="root",
            passwd="Geetha" # Based on the user's input
        )
        cursor = conn.cursor()
        
        # Create Database
        cursor.execute("CREATE DATABASE IF NOT EXISTS student_tracker_db")
        print("Successfully created/verified database 'student_tracker_db'.")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")
        print("Please ensure MySQL is running and credentials are correct.")

if __name__ == "__main__":
    setup_db()

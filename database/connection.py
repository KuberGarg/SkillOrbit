import mysql.connector
from mysql.connector import Error

def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="skillorbit_db"
        )

        if connection.is_connected():
            print("Successfully connected")
        return connection

    except Error as e:
        print("Connection Error:", e)
        return None


# Test connection
if __name__ == "__main__":
    connection = create_connection()
    
    if connection:
        print("Database is ready!")
        connection.close()
import mysql.connector

def get_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="M52535253ali@",
        database="sports_data"
    )
    return conn
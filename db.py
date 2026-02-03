import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="hindustan1947",
        database="DBMS"
    )

def fetch(query, params=None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params or ())
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return data


def execute(query, params=None):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="hindustan1947",
        database="DBMS"
    )
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    cursor.close()
    conn.close()

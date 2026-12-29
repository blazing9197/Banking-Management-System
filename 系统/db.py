# db.py
import pymysql

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='200412',
        database='keshe',
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

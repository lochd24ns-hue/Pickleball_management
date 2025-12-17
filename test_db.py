# test_db.py
import pymysql

def test_database():
    try:
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="pickleball_db",
            port=3306,
            cursorclass=pymysql.cursors.DictCursor
        )
        
        cursor = connection.cursor()
        
        # Kiểm tra bảng courts
        cursor.execute("SELECT * FROM courts")
        courts = cursor.fetchall()
        
        print(f"Có {len(courts)} sân trong database:")
        for court in courts:
            print(f"ID: {court['id']}, Tên: {court['name']}, Trạng thái: {court['status']}")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"Lỗi: {e}")

if __name__ == "__main__":
    test_database()
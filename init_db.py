# init_db.py
import pymysql

def init_database():
    """Khởi tạo database và các bảng"""
    try:
        # Kết nối MySQL (chưa chọn database)
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            port=3306
        )
        
        cursor = connection.cursor()
        
        # Tạo database nếu chưa tồn tại
        cursor.execute("CREATE DATABASE IF NOT EXISTS pickleball_db")
        cursor.execute("USE pickleball_db")
        
        print("Database 'pickleball_db' đã sẵn sàng!")
        
        # Tạo bảng courts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                type VARCHAR(50) DEFAULT 'Tiêu chuẩn',
                status VARCHAR(20) DEFAULT 'available',
                price_per_hour DECIMAL(10,2) DEFAULT 100000.00
            )
        """)
        
        # Tạo bảng bookings
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                court_id INT,
                customer_name VARCHAR(100) NOT NULL,
                phone VARCHAR(20),
                booking_date DATE,
                start_time TIME,
                end_time TIME,
                total_price DECIMAL(10,2),
                status VARCHAR(20) DEFAULT 'confirmed',
                booking_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (court_id) REFERENCES courts(id)
            )
        """)
        
        # Thêm dữ liệu mẫu
        cursor.execute("""
            INSERT IGNORE INTO courts (name, type, price_per_hour) VALUES
            ('Sân 1 - Pickleball', 'Tiêu chuẩn', 150000),
            ('Sân 2 - Pickleball', 'Tiêu chuẩn', 150000),
            ('Sân 3 - Pickleball', 'VIP', 250000),
            ('Sân 4 - Pickleball', 'VIP', 250000),
            ('Sân 5 - Pickleball', 'Cao cấp', 350000)
        """)
        
        connection.commit()
        print("Đã tạo bảng và thêm dữ liệu mẫu thành công!")
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"Lỗi khi khởi tạo database: {e}")

if __name__ == "__main__":
    init_database()
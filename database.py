import pymysql
import pandas as pd
from datetime import datetime
import sys


class DatabaseManager:
    def __init__(self):
        try:
            self.connection = pymysql.connect(
                host="localhost",
                user="root",
                password="",
                database="pickleball_db",
                port=3306,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            print("✅ Kết nối database thành công!")
            self.create_tables()
            self.fix_null_status()
        except pymysql.Error as err:
            print(f"❌ Lỗi kết nối database: {err}")
            sys.exit(1)
    
    def create_tables(self):
        """Tạo các bảng nếu chưa tồn tại"""
        with self.connection.cursor() as cursor:
            # Bảng sân
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS courts (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    type VARCHAR(50) DEFAULT 'Tiêu chuẩn',
                    status VARCHAR(20) DEFAULT 'available',
                    price_per_hour DECIMAL(10,2) DEFAULT 100000.00
                )
            """)
            
            # Bảng đặt sân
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
            
            self.connection.commit()
            print("✅ Đã tạo các bảng thành công!")
    
    def fix_null_status(self):
        """Sửa các bản ghi có status = NULL"""
        with self.connection.cursor() as cursor:
            cursor.execute("UPDATE courts SET status = 'available' WHERE status IS NULL")
            self.connection.commit()
            print("✅ Đã sửa status NULL thành 'available'")
    
    def add_court(self, name, court_type, price):
        """Thêm sân mới"""
        with self.connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO courts (name, type, status, price_per_hour)
                VALUES (%s, %s, 'available', %s)
                """,
                (name, court_type, float(price))
            )
            self.connection.commit()
            print(f"✅ Đã thêm sân: {name} - {court_type} - {price}")
            return True
    
    # ================ CÁC PHƯƠNG THỨC GET ================
    
    def get_all_courts(self):
        """Lấy tất cả sân"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT * FROM courts ORDER BY id")
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Lỗi get_all_courts: {e}")
            return []
    
    def get_available_courts(self, date=None):
        """
        Lấy danh sách sân trống
        date: ngày cần kiểm tra (format: YYYY-MM-DD)
        """
        try:
            # Câu lệnh SQL lấy sân trống
            if date:
                query = """
                    SELECT c.* FROM courts c 
                    WHERE c.status = 'available'
                    AND c.id NOT IN (
                        SELECT b.court_id FROM bookings b 
                        WHERE b.booking_date = %s 
                        AND b.status = 'confirmed'
                    )
                    ORDER BY c.id
                """
                with self.connection.cursor() as cursor:
                    cursor.execute(query, (date,))
                    results = cursor.fetchall()
            else:
                query = "SELECT * FROM courts WHERE status = 'available' ORDER BY id"
                with self.connection.cursor() as cursor:
                    cursor.execute(query)
                    results = cursor.fetchall()
            
            return results
            
        except Exception as e:
            print(f"❌ Lỗi get_available_courts: {e}")
            return []
    
    def book_court(self, court_id, customer_name, phone, date, start_time, end_time):
        """Đặt sân"""
        try:
            with self.connection.cursor() as cursor:
                # Lấy giá sân
                cursor.execute("SELECT price_per_hour FROM courts WHERE id = %s", (court_id,))
                result = cursor.fetchone()
                
                if not result:
                    raise ValueError(f"Không tìm thấy sân ID: {court_id}")
                
                price_per_hour = float(result['price_per_hour'])
                
                # Tính số giờ
                if isinstance(start_time, str):
                    start_dt = datetime.strptime(start_time, "%H:%M")
                else:
                    start_dt = datetime.strptime(str(start_time), "%H:%M:%S")
                    
                if isinstance(end_time, str):
                    end_dt = datetime.strptime(end_time, "%H:%M")
                else:
                    end_dt = datetime.strptime(str(end_time), "%H:%M:%S")
                    
                hours = (end_dt - start_dt).seconds / 3600
                
                if hours <= 0:
                    raise ValueError("Thời gian không hợp lệ")
                
                total_price = price_per_hour * hours
                
                # Thêm booking
                cursor.execute("""
                    INSERT INTO bookings 
                    (court_id, customer_name, phone, booking_date, start_time, end_time, total_price, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'confirmed')
                """, (court_id, customer_name, phone, date, start_time.strftime("%H:%M:%S") if hasattr(start_time, 'strftime') else start_time, 
                      end_time.strftime("%H:%M:%S") if hasattr(end_time, 'strftime') else end_time, total_price))
                
                # Cập nhật status sân
                cursor.execute("UPDATE courts SET status = 'booked' WHERE id = %s", (court_id,))
                
                self.connection.commit()
                
                print(f"✅ Đã đặt sân: Sân {court_id} - {customer_name} - {date}")
                return True
                
        except Exception as e:
            print(f"❌ Lỗi khi đặt sân: {e}")
            self.connection.rollback()
            raise e
    
    def get_bookings(self, start_date=None, end_date=None):
        """Lấy danh sách đặt sân"""
        try:
            query = """
                SELECT b.*, c.name as court_name 
                FROM bookings b 
                JOIN courts c ON b.court_id = c.id
                WHERE 1=1
            """
            
            params = []
            if start_date:
                query += " AND b.booking_date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND b.booking_date <= %s"
                params.append(end_date)
            
            query += " ORDER BY b.booking_date DESC, b.start_time"
            
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Lỗi get_bookings: {e}")
            return []
    
    def get_revenue_summary(self, start_date=None, end_date=None):
        """Thống kê doanh thu"""
        try:
            query = """
                SELECT 
                    booking_date,
                    COUNT(*) as total_bookings,
                    SUM(total_price) as daily_revenue
                FROM bookings 
                WHERE status = 'confirmed'
            """
            
            params = []
            if start_date:
                query += " AND booking_date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND booking_date <= %s"
                params.append(end_date)
            
            query += " GROUP BY booking_date ORDER BY booking_date"
            
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                
                # Chuyển sang DataFrame
                df = pd.DataFrame(results)
                
                if not df.empty and 'daily_revenue' in df.columns:
                    df['daily_revenue'] = pd.to_numeric(df['daily_revenue'], errors='coerce').fillna(0)
                
                return df
                
        except Exception as e:
            print(f"❌ Lỗi get_revenue_summary: {e}")
            return pd.DataFrame()
    
    def add_member(self, name, phone, email, membership_type):
        """Thêm hội viên"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO members (name, phone, email, membership_type, join_date)
                    VALUES (%s, %s, %s, %s, CURDATE())
                """, (name, phone, email, membership_type))
                self.connection.commit()
                return True
        except Exception as e:
            print(f"❌ Lỗi add_member: {e}")
            return False
    
    def get_members(self):
        """Lấy danh sách hội viên"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT * FROM members ORDER BY name")
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Lỗi get_members: {e}")
            return []
    
    def close(self):
        """Đóng kết nối"""
        if self.connection:
            self.connection.close()
            print("✅ Đã đóng kết nối database")


# Test database
if __name__ == "__main__":
    db = DatabaseManager()
    
    # Kiểm tra và thêm dữ liệu mẫu nếu cần
    courts = db.get_all_courts()
    print(f"\n📊 Tổng số sân: {len(courts)}")
    
    if len(courts) == 0:
        print("Thêm dữ liệu mẫu...")
        sample_courts = [
            ("Sân 1 - Pickleball", "Tiêu chuẩn", 150000),
            ("Sân 2 - Pickleball", "Tiêu chuẩn", 150000),
            ("Sân 3 - Pickleball", "VIP", 250000),
            ("Sân 4 - Pickleball", "VIP", 250000),
            ("Sân 5 - Pickleball", "Cao cấp", 350000),
        ]
        
        for name, ctype, price in sample_courts:
            db.add_court(name, ctype, price)
        
        courts = db.get_all_courts()
    
    for court in courts:
        print(f"  {court['id']}: {court['name']} - {court['type']} - {court['status']} - {court['price_per_hour']:,.0f} VNĐ")
    
    db.close()
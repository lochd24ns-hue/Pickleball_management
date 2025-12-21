import pymysql
import pandas as pd
from datetime import datetime, timedelta
import sys


class DatabaseManager:
    def __init__(self):
        try:
            self.connection = pymysql.connect(
                host="localhost",
                user="root",
                password="",  # TODO: Thay đổi mật khẩu trong production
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
                    FOREIGN KEY (court_id) REFERENCES courts(id),
                    INDEX idx_booking_lookup (court_id, booking_date, status)
                )
            """)
            
            # Bảng members (nếu cần)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    phone VARCHAR(20),
                    email VARCHAR(100),
                    membership_type VARCHAR(50),
                    join_date DATE
                )
            """)
            
            self.connection.commit()
            print("✅ Đã tạo các bảng thành công!")
    
    def fix_null_status(self):
        """Sửa các bản ghi có status = NULL"""
        with self.connection.cursor() as cursor:
            cursor.execute("UPDATE courts SET status = 'available' WHERE status IS NULL")
            self.connection.commit()
    
    def add_court(self, name, court_type, price):
        """Thêm sân mới"""
        try:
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
        except Exception as e:
            print(f"❌ Lỗi add_court: {e}")
            self.connection.rollback()
            return False
    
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
    
    def get_available_courts(self, date=None, start_time=None, end_time=None):
        """
        Lấy danh sách sân trống
        date: ngày cần kiểm tra (format: YYYY-MM-DD)
        start_time: giờ bắt đầu (format: HH:MM hoặc HH:MM:SS)
        end_time: giờ kết thúc (format: HH:MM hoặc HH:MM:SS)
        """
        try:
            if date and start_time and end_time:
                # Lấy sân trống trong khung giờ cụ thể
                query = """
                    SELECT c.* FROM courts c 
                    WHERE c.id NOT IN (
                        SELECT b.court_id FROM bookings b 
                        WHERE b.booking_date = %s 
                        AND b.status = 'confirmed'
                        AND NOT (b.end_time <= %s OR b.start_time >= %s)
                    )
                    ORDER BY c.id
                """
                with self.connection.cursor() as cursor:
                    cursor.execute(query, (date, start_time, end_time))
                    results = cursor.fetchall()
            elif date:
                # Lấy sân có ít nhất 1 khung giờ trống trong ngày
                query = """
                    SELECT c.* FROM courts c 
                    ORDER BY c.id
                """
                with self.connection.cursor() as cursor:
                    cursor.execute(query)
                    results = cursor.fetchall()
            else:
                # Lấy tất cả sân
                query = "SELECT * FROM courts ORDER BY id"
                with self.connection.cursor() as cursor:
                    cursor.execute(query)
                    results = cursor.fetchall()
            
            return results
            
        except Exception as e:
            print(f"❌ Lỗi get_available_courts: {e}")
            return []
    
    def check_court_availability(self, court_id, date, start_time, end_time):
        """
        Kiểm tra xem sân có trống trong khung giờ không
        Returns: True nếu trống, False nếu đã được đặt
        """
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) as count FROM bookings 
                    WHERE court_id = %s 
                    AND booking_date = %s 
                    AND status = 'confirmed'
                    AND NOT (end_time <= %s OR start_time >= %s)
                """, (court_id, date, start_time, end_time))
                
                result = cursor.fetchone()
                return result['count'] == 0
        except Exception as e:
            print(f"❌ Lỗi check_court_availability: {e}")
            return False
    
    def book_court(self, court_id, customer_name, phone, date, start_time, end_time):
        """Đặt sân với kiểm tra trùng lịch"""
        try:
            with self.connection.cursor() as cursor:
                # 1. Kiểm tra sân có tồn tại không
                cursor.execute("SELECT price_per_hour, name FROM courts WHERE id = %s", (court_id,))
                result = cursor.fetchone()
                
                if not result:
                    raise ValueError(f"Không tìm thấy sân ID: {court_id}")
                
                price_per_hour = float(result['price_per_hour'])
                court_name = result['name']
                
                # 2. Chuẩn hóa thời gian
                if isinstance(start_time, str):
                    if len(start_time.split(':')) == 2:
                        start_time = start_time + ":00"
                    start_dt = datetime.strptime(start_time, "%H:%M:%S")
                else:
                    start_dt = datetime.strptime(str(start_time), "%H:%M:%S")
                    
                if isinstance(end_time, str):
                    if len(end_time.split(':')) == 2:
                        end_time = end_time + ":00"
                    end_dt = datetime.strptime(end_time, "%H:%M:%S")
                else:
                    end_dt = datetime.strptime(str(end_time), "%H:%M:%S")
                
                # 3. Validate thời gian
                if start_dt >= end_dt:
                    raise ValueError("Thời gian bắt đầu phải trước thời gian kết thúc")
                
                hours = (end_dt - start_dt).seconds / 3600
                
                if hours <= 0:
                    raise ValueError("Thời gian không hợp lệ")
                
                # 4. Kiểm tra trùng lịch
                cursor.execute("""
                    SELECT COUNT(*) as count FROM bookings 
                    WHERE court_id = %s 
                    AND booking_date = %s 
                    AND status = 'confirmed'
                    AND NOT (end_time <= %s OR start_time >= %s)
                """, (court_id, date, start_time, end_time))
                
                conflict = cursor.fetchone()
                if conflict['count'] > 0:
                    raise ValueError(f"Sân {court_name} đã được đặt trong khung giờ {start_time} - {end_time} ngày {date}")
                
                # 5. Tính tổng tiền
                total_price = price_per_hour * hours
                
                # 6. Thêm booking
                cursor.execute("""
                    INSERT INTO bookings 
                    (court_id, customer_name, phone, booking_date, start_time, end_time, total_price, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'confirmed')
                """, (court_id, customer_name, phone, date, start_time, end_time, total_price))
                
                self.connection.commit()
                
                print(f"✅ Đã đặt sân: {court_name} - {customer_name} - {date} ({start_time} - {end_time})")
                print(f"   Tổng tiền: {total_price:,.0f} VNĐ")
                return True
                
        except ValueError as ve:
            print(f"❌ Lỗi: {ve}")
            raise ve
        except Exception as e:
            print(f"❌ Lỗi khi đặt sân: {e}")
            self.connection.rollback()
            raise e
    
    def cancel_booking(self, booking_id):
        """Hủy đặt sân"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE bookings 
                    SET status = 'cancelled' 
                    WHERE id = %s
                """, (booking_id,))
                
                self.connection.commit()
                print(f"✅ Đã hủy đặt sân ID: {booking_id}")
                return True
        except Exception as e:
            print(f"❌ Lỗi cancel_booking: {e}")
            self.connection.rollback()
            return False
    
    def get_bookings(self, start_date=None, end_date=None, status=None):
        """Lấy danh sách đặt sân"""
        try:
            query = """
                SELECT b.*, c.name as court_name, c.type as court_type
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
            if status:
                query += " AND b.status = %s"
                params.append(status)
            
            query += " ORDER BY b.booking_date DESC, b.start_time"
            
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Lỗi get_bookings: {e}")
            return []
    
    def get_court_schedule(self, court_id, date):
        """Lấy lịch đặt của một sân trong ngày"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM bookings
                    WHERE court_id = %s 
                    AND booking_date = %s
                    AND status = 'confirmed'
                    ORDER BY start_time
                """, (court_id, date))
                return cursor.fetchall()
        except Exception as e:
            print(f"❌ Lỗi get_court_schedule: {e}")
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
    
    def get_total_revenue(self, start_date=None, end_date=None):
        """Lấy tổng doanh thu"""
        try:
            query = """
                SELECT SUM(total_price) as total_revenue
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
            
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                result = cursor.fetchone()
                return float(result['total_revenue'] or 0)
        except Exception as e:
            print(f"❌ Lỗi get_total_revenue: {e}")
            return 0.0
    
    # ================ MEMBER MANAGEMENT ================
    
    def add_member(self, name, phone, email, membership_type):
        """Thêm hội viên"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO members (name, phone, email, membership_type, join_date)
                    VALUES (%s, %s, %s, %s, CURDATE())
                """, (name, phone, email, membership_type))
                self.connection.commit()
                print(f"✅ Đã thêm hội viên: {name}")
                return True
        except Exception as e:
            print(f"❌ Lỗi add_member: {e}")
            self.connection.rollback()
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
    
    print("\n📋 Danh sách sân:")
    for court in courts:
        print(f"  {court['id']}: {court['name']} - {court['type']} - {court['price_per_hour']:,.0f} VNĐ")
    
    # Test booking
    print("\n🧪 Test đặt sân...")
    try:
        # Thử đặt sân
        db.book_court(1, "Nguyễn Văn A", "0901234567", "2024-12-25", "08:00", "10:00")
        
        # Thử đặt trùng (phải báo lỗi)
        print("\nThử đặt trùng lịch...")
        db.book_court(1, "Trần Văn B", "0907654321", "2024-12-25", "09:00", "11:00")
    except ValueError as e:
        print(f"✅ Hệ thống đã chặn đặt trùng lịch: {e}")
    
    db.close()
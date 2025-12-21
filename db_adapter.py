from datetime import date
import pymysql
import pandas as pd
from database import DatabaseManager as BaseDB


class DatabaseManager:
    """
    Adapter around `database.DatabaseManager` to provide the API
    expected by the GUI files in this repo.
    
    This adapter adds:
    - GUI-friendly method names
    - Additional validation
    - Error message formatting
    - Compatibility layer between GUI and database
    """
    
    def __init__(self):
        self.db = BaseDB()
        self.connection = self.db.connection

    def create_tables_if_not_exist(self):
        """Base DB already creates tables on init"""
        return

    # ==================== COURT MANAGEMENT ====================
    
    def get_all_courts(self):
        """Get all courts"""
        return self.db.get_all_courts()

    def get_available_courts(self, date_str=None, start_time=None, end_time=None):
        """
        Get available courts
        
        Args:
            date_str: Date in format YYYY-MM-DD
            start_time: Start time in format HH:MM or HH:MM:SS (optional)
            end_time: End time in format HH:MM or HH:MM:SS (optional)
        """
        return self.db.get_available_courts(date_str, start_time, end_time)
    
    def check_court_availability(self, court_id, date_str, start_time, end_time):
        """
        Check if a court is available at specific time
        
        Returns:
            bool: True if available, False if booked
        """
        return self.db.check_court_availability(court_id, date_str, start_time, end_time)

    def add_court(self, name, court_type, price):
        """Add a new court"""
        return self.db.add_court(name, court_type, price)

    def update_court_status(self, court_id, new_status):
        """
        Update court status
        
        Args:
            court_id: Court ID
            new_status: One of ['available', 'booked', 'maintenance', 'closed']
        
        Returns:
            bool: True if success, False if failed
        """
        try:
            allowed_statuses = ['available', 'booked', 'maintenance', 'closed']
            if new_status not in allowed_statuses:
                print(f"❌ Invalid status: {new_status}")
                return False
                
            with self.connection.cursor() as cursor:
                cursor.execute("UPDATE courts SET status = %s WHERE id = %s", 
                             (new_status, court_id))
                self.connection.commit()
                
            print(f"✅ Updated court {court_id} status to {new_status}")
            return True
            
        except Exception as e:
            print(f"❌ Error updating court status: {e}")
            self.connection.rollback()
            return False

    def get_court_status_options(self):
        """Get list of valid court status options"""
        return ['available', 'booked', 'maintenance', 'closed']

    # ==================== BOOKING MANAGEMENT ====================

    def book_court(self, court_id, customer_name, phone, date_str, start_time, end_time):
        """
        Book a court
        
        This method includes conflict checking and automatic validation
        """
        return self.db.book_court(court_id, customer_name, phone, 
                                 date_str, start_time, end_time)

    def get_all_bookings(self):
        """Get all bookings (no date filter)"""
        return self.db.get_bookings()

    def get_today_bookings(self):
        """Get today's bookings only"""
        today = date.today().strftime('%Y-%m-%d')
        return self.db.get_bookings(today, today)
    
    def get_bookings(self, start_date=None, end_date=None, status=None):
        """
        Get bookings with optional filters
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            status: Booking status filter
        """
        return self.db.get_bookings(start_date, end_date, status)
    
    def cancel_booking(self, booking_id):
        """Cancel a booking"""
        return self.db.cancel_booking(booking_id)
    
    def get_court_schedule(self, court_id, date_str):
        """Get schedule for a specific court on a specific date"""
        return self.db.get_court_schedule(court_id, date_str)

    # ==================== MEMBER MANAGEMENT ====================

    def add_member(self, name, phone, email, membership_type):
        """
        Add a new member with validation
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            # Validation
            if not name or len(name.strip()) < 2:
                return False, 'Tên hội viên phải có ít nhất 2 ký tự'
            
            if not phone or len(phone.strip()) < 10:
                return False, 'Số điện thoại phải có ít nhất 10 chữ số'

            # Check for duplicate phone
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT id FROM members WHERE phone = %s", (phone.strip(),))
                if cursor.fetchone():
                    return False, f'Số điện thoại {phone} đã được đăng ký'

                # Check for duplicate email if provided
                if email and email.strip():
                    cursor.execute("SELECT id FROM members WHERE email = %s", (email.strip(),))
                    if cursor.fetchone():
                        return False, f'Email {email} đã được đăng ký'

                # Insert new member
                email_value = email.strip() if email and email.strip() else None
                cursor.execute(
                    """INSERT INTO members (name, phone, email, membership_type, join_date) 
                       VALUES (%s, %s, %s, %s, CURDATE())""",
                    (name.strip(), phone.strip(), email_value, membership_type)
                )
                self.connection.commit()
                
                return True, f"Đã thêm hội viên '{name}' thành công!"

        except pymysql.IntegrityError as e:
            msg = str(e)
            if 'Duplicate' in msg:
                if 'phone' in msg.lower():
                    return False, 'Số điện thoại đã tồn tại trong hệ thống'
                elif 'email' in msg.lower():
                    return False, 'Email đã tồn tại trong hệ thống'
                return False, 'Thông tin đã tồn tại trong hệ thống'
            return False, f'Lỗi database: {msg}'
            
        except Exception as e:
            print(f"❌ Error adding member: {e}")
            return False, f'Lỗi hệ thống: {str(e)}'

    def get_all_members(self):
        """Get all members"""
        return self.db.get_members()

    def get_members(self):
        """Alias for get_all_members()"""
        return self.get_all_members()
    
    def delete_member(self, member_id):
        """
        Delete a member
        
        Returns:
            tuple: (success: bool, message: str)
        """
        try:
            with self.connection.cursor() as cursor:
                # Check if member exists
                cursor.execute("SELECT name FROM members WHERE id = %s", (member_id,))
                result = cursor.fetchone()
                
                if not result:
                    return False, 'Không tìm thấy hội viên'
                
                member_name = result['name']
                
                # Delete member
                cursor.execute("DELETE FROM members WHERE id = %s", (member_id,))
                self.connection.commit()
                
                return True, f"Đã xóa hội viên '{member_name}'"
                
        except Exception as e:
            print(f"❌ Error deleting member: {e}")
            self.connection.rollback()
            return False, f'Không thể xóa hội viên: {str(e)}'

    # ==================== REPORTING & STATISTICS ====================

    def get_revenue_summary(self, start_date=None, end_date=None):
        """
        Get revenue summary for a date range
        
        Returns:
            DataFrame with columns: booking_date, total_bookings, daily_revenue
        """
        return self.db.get_revenue_summary(start_date, end_date)
    
    def get_total_revenue(self, start_date=None, end_date=None):
        """Get total revenue for a date range"""
        return self.db.get_total_revenue(start_date, end_date)

    # ==================== UTILITY METHODS ====================

    def close(self):
        """Close database connection"""
        return self.db.close()
    
    def test_connection(self):
        """
        Test database connection
        
        Returns:
            bool: True if connected, False otherwise
        """
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except:
            return False


# ==================== TESTING ====================
if __name__ == "__main__":
    print("Testing db_adapter.py...")
    
    try:
        db = DatabaseManager()
        
        # Test connection
        if db.test_connection():
            print("✅ Database connection OK")
        else:
            print("❌ Database connection failed")
            exit(1)
        
        # Test get courts
        courts = db.get_all_courts()
        print(f"✅ Found {len(courts)} courts")
        
        # Test get members
        members = db.get_all_members()
        print(f"✅ Found {len(members)} members")
        
        # Test get bookings
        bookings = db.get_all_bookings()
        print(f"✅ Found {len(bookings)} bookings")
        
        print("\n✅ All adapter tests passed!")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Adapter test failed: {e}")
        import traceback
        traceback.print_exc()
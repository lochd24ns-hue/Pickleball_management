from datetime import date
import pymysql
import pandas as pd
from database import DatabaseManager as BaseDB


class DatabaseManager:
    """Adapter around `database.DatabaseManager` to provide the API
    expected by the GUI files in this repo.
    """
    def __init__(self):
        self.db = BaseDB()
        self.connection = self.db.connection

    def create_tables_if_not_exist(self):
        # base DB already creates tables on init
        return

    def get_all_courts(self):
        return self.db.get_all_courts()

    def get_available_courts(self, date_str=None):
        return self.db.get_available_courts(date_str)

    def add_court(self, name, court_type, price):
        return self.db.add_court(name, court_type, price)

    def update_court_status(self, court_id, new_status):
        try:
            allowed_statuses = ['available', 'booked', 'maintenance', 'closed']
            if new_status not in allowed_statuses:
                raise ValueError('Invalid status')
            with self.connection.cursor() as cursor:
                cursor.execute("UPDATE courts SET status = %s WHERE id = %s", (new_status, court_id))
                self.connection.commit()
            return True
        except Exception:
            return False

    def get_court_status_options(self):
        return ['available', 'booked', 'maintenance', 'closed']

    def book_court(self, court_id, customer_name, phone, date_str, start_time, end_time):
        return self.db.book_court(court_id, customer_name, phone, date_str, start_time, end_time)

    def get_all_bookings(self):
        return self.db.get_bookings()

    def get_today_bookings(self):
        today = date.today().strftime('%Y-%m-%d')
        return self.db.get_bookings(today, today)

    def add_member(self, name, phone, email, membership_type):
        # perform basic validation and duplicate check, return (success, message)
        try:
            if not name or len(name.strip()) < 2:
                return False, 'Tên hội viên phải có ít nhất 2 ký tự'
            if not phone or len(phone.strip()) < 7:
                return False, 'Số điện thoại không hợp lệ'

            with self.connection.cursor() as cursor:
                cursor.execute("SELECT id FROM members WHERE phone = %s", (phone,))
                if cursor.fetchone():
                    return False, 'Số điện thoại đã được đăng ký'

                email_value = email.strip() if email and email.strip() else None
                cursor.execute(
                    "INSERT INTO members (name, phone, email, membership_type, join_date) VALUES (%s, %s, %s, %s, CURDATE())",
                    (name.strip(), phone.strip(), email_value, membership_type)
                )
                self.connection.commit()
                return True, f"Đã thêm hội viên '{name}' thành công!"

        except pymysql.IntegrityError as e:
            msg = str(e)
            if 'Duplicate' in msg:
                return False, 'Số điện thoại hoặc email đã tồn tại'
            return False, f'Lỗi database: {msg}'
        except Exception as e:
            return False, f'Lỗi hệ thống: {str(e)}'

    def get_all_members(self):
        return self.db.get_members()

    def get_members(self):
        return self.get_all_members()

    def get_revenue_summary(self, start_date=None, end_date=None):
        return self.db.get_revenue_summary(start_date, end_date)

    def close(self):
        return self.db.close()

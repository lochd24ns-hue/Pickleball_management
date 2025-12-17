# auto_calculate.py
import tkinter as tk
from tkinter import ttk
from datetime import datetime

class AutoPriceCalculator:
    """Lớp tính giá tự động"""
    
    @staticmethod
    def calculate_price(price_per_hour, start_time_str, end_time_str):
        """
        Tính tổng giá dựa trên giá/giờ và thời gian
        
        Args:
            price_per_hour: Giá mỗi giờ (số)
            start_time_str: Giờ bắt đầu (HH:MM)
            end_time_str: Giờ kết thúc (HH:MM)
        
        Returns:
            Tổng giá (float) hoặc None nếu lỗi
        """
        try:
            # Kiểm tra đầu vào
            if not start_time_str or not end_time_str:
                return None
            
            # Chuyển đổi thời gian
            start_dt = datetime.strptime(start_time_str, "%H:%M")
            end_dt = datetime.strptime(end_time_str, "%H:%M")
            
            # Tính số giờ
            time_diff = end_dt - start_dt
            hours = time_diff.seconds / 3600
            
            # Kiểm tra thời gian hợp lệ
            if hours <= 0:
                return None
            
            # Tính tổng giá
            total_price = price_per_hour * hours
            
            return total_price
            
        except Exception as e:
            print(f"Lỗi tính giá: {e}")
            return None
    
    @staticmethod
    def format_price(price):
        """Định dạng giá tiền"""
        if price is None:
            return "0 VNĐ"
        return f"{price:,.0f} VNĐ"
    
    @staticmethod
    def calculate_hours(start_time_str, end_time_str):
        """Chỉ tính số giờ"""
        try:
            start_dt = datetime.strptime(start_time_str, "%H:%M")
            end_dt = datetime.strptime(end_time_str, "%H:%M")
            
            hours = (end_dt - start_dt).seconds / 3600
            return max(hours, 0)  # Đảm bảo không âm
            
        except:
            return 0
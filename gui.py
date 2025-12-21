"""
QUẢN LÝ SÂN PICKLEBALL - Fixed & Optimized Version
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd
import numpy as np

# Use adapter to avoid duplicating DB logic across files
from db_adapter import DatabaseManager


# ==================== GIAO DIỆN CHÍNH ====================
class PickleballApp:
    def __init__(self, root):
        self.root = root
        self.root.title(" QUẢN LÝ SÂN PICKLEBALL")
        self.root.geometry("1300x750")
        
        # Colors
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#34495e'
        }
        
        # Current chart figure (for cleanup)
        self.current_figure = None
        
        # Setup UI
        self.setup_ui()
        
        # Database
        try:
            self.db = DatabaseManager()
            if not self.db.test_connection():
                raise Exception("Database connection test failed")
            self.status_var.set("Đã kết nối database - Sẵn sàng")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể kết nối database:\n{e}")
            self.root.destroy()
            return
        
        # Load initial data
        self.load_initial_data()
        
        # Update time
        self.update_time()
    
    def setup_ui(self):
        """Thiết lập giao diện"""
        # Main container
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header
        self.create_header()
        
        # Notebook (tabs)
        self.create_notebook()
        
        # Status bar
        self.create_status_bar()
    
    def create_header(self):
        """Tạo header"""
        header_frame = tk.Frame(self.main_container, bg=self.colors['primary'], height=80)
        header_frame.pack(fill='x', pady=(0, 10))
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header_frame,
                              text=" HỆ THỐNG QUẢN LÝ SÂN PICKLEBALL",
                              font=('Arial', 20, 'bold'),
                              bg=self.colors['primary'],
                              fg='white')
        title_label.pack(side='left', padx=20, pady=20)
        
        # Time display
        self.time_label = tk.Label(header_frame,
                                  text="",
                                  font=('Arial', 10),
                                  bg=self.colors['primary'],
                                  fg='white')
        self.time_label.pack(side='right', padx=20, pady=20)
    
    def create_notebook(self):
        """Tạo notebook với các tab"""
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(fill='both', expand=True)
        
        # Tạo các tab
        self.tab1 = self.create_tab1()  # Quản lý sân
        self.tab2 = self.create_tab2()  # Đặt sân
        self.tab3 = self.create_tab3()  # Hội viên
        self.tab4 = self.create_tab4()  # Booking list
        self.tab5 = self.create_tab5()  # Dashboard
        
        # Thêm tabs vào notebook
        self.notebook.add(self.tab1, text=" SÂN")
        self.notebook.add(self.tab2, text=" ĐẶT SÂN")
        self.notebook.add(self.tab3, text="👥 HỘI VIÊN")
        self.notebook.add(self.tab4, text=" DANH SÁCH ĐẶT")
        self.notebook.add(self.tab5, text=" DASHBOARD")
    
    def create_tab1(self):
        """Tab 1: Quản lý sân"""
        tab = tk.Frame(self.notebook, bg='white')
        
        # Title
        tk.Label(tab, text="QUẢN LÝ SÂN BÃI", font=('Arial', 16, 'bold'),
                bg='white').pack(pady=20)
        
        # Two columns layout
        main_frame = tk.Frame(tab, bg='white')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # ========== LEFT: Add court form ==========
        left_frame = tk.LabelFrame(main_frame, text=" THÊM SÂN MỚI", bg='white', padx=20, pady=20)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Form fields
        tk.Label(left_frame, text="Tên sân:", bg='white').grid(row=0, column=0, sticky='w', pady=5)
        self.court_name_entry = tk.Entry(left_frame, width=30)
        self.court_name_entry.grid(row=0, column=1, pady=5, padx=10)
        
        tk.Label(left_frame, text="Loại sân:", bg='white').grid(row=1, column=0, sticky='w', pady=5)
        self.court_type_combo = ttk.Combobox(left_frame, values=["Tiêu chuẩn", "VIP", "Cao cấp"],
                                           width=27, state="readonly")
        self.court_type_combo.grid(row=1, column=1, pady=5, padx=10)
        self.court_type_combo.current(0)
        
        tk.Label(left_frame, text="Giá/giờ (VNĐ):", bg='white').grid(row=2, column=0, sticky='w', pady=5)
        self.court_price_entry = tk.Entry(left_frame, width=30)
        self.court_price_entry.grid(row=2, column=1, pady=5, padx=10)
        self.court_price_entry.insert(0, "150000")
        
        # Add court button
        tk.Button(left_frame, text=" THÊM SÂN", bg=self.colors['success'], fg='white',
                 command=self.add_court, width=20).grid(row=3, column=0, columnspan=2, pady=20)
        
        # ========== RIGHT: Court management ==========
        right_frame = tk.LabelFrame(main_frame, text=" QUẢN LÝ SÂN", bg='white', padx=20, pady=20)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Toolbar
        toolbar = tk.Frame(right_frame, bg='white')
        toolbar.pack(fill='x', pady=(0, 10))
        
        tk.Button(toolbar, text=" Làm mới", bg=self.colors['secondary'], fg='white',
                 command=self.load_courts).pack(side='left', padx=5)
        
        tk.Button(toolbar, text=" Đổi trạng thái", bg=self.colors['warning'], fg='white',
                 command=self.show_change_status_dialog).pack(side='left', padx=5)
        
        tk.Button(toolbar, text=" Xóa sân", bg=self.colors['danger'], fg='white',
                 command=self.delete_court).pack(side='right', padx=5)
        
        # Treeview
        columns = ("ID", "Tên sân", "Loại", "Trạng thái", "Giá/giờ")
        self.court_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=12)
        
        col_widths = [60, 200, 100, 120, 120]
        for idx, col in enumerate(columns):
            self.court_tree.heading(col, text=col)
            self.court_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.court_tree.yview)
        self.court_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.court_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Selected court info
        self.selected_court_label = tk.Label(right_frame,
                                            text=" Chọn một sân để quản lý",
                                            font=('Arial', 9, 'italic'),
                                            bg='white',
                                            fg=self.colors['dark'])
        self.selected_court_label.pack(pady=5)
        
        # Bind selection event
        self.court_tree.bind('<<TreeviewSelect>>', self.on_court_selected)
        
        return tab
    
    def on_court_selected(self, event):
        """Khi chọn sân từ treeview"""
        selected = self.court_tree.selection()
        if selected:
            item = self.court_tree.item(selected[0])
            values = item['values']
            if values and len(values) >= 2:
                court_name = values[1]
                court_status = values[3]
                self.selected_court_label.config(
                    text=f" Đã chọn: {court_name} - Trạng thái: {court_status}",
                    fg=self.colors['success']
                )

    def show_change_status_dialog(self):
        """Hiển thị dialog thay đổi trạng thái sân"""
        selected = self.court_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn sân từ danh sách!")
            return
        
        item = self.court_tree.item(selected[0])
        values = item['values']
        
        if not values or len(values) < 5:
            messagebox.showerror("Lỗi", "Dữ liệu sân không hợp lệ!")
            return
        
        court_id = values[0]
        court_name = values[1]
        current_status_display = values[3]
        
        # Chuyển đổi từ tiếng Việt sang tiếng Anh
        status_map = {
            "Có sẵn": "available",
            "Đã đặt": "booked", 
            "Bảo trì": "maintenance",
            "Đóng cửa": "closed"
        }
        
        current_status = "available"
        for vi_text, en_text in status_map.items():
            if vi_text in current_status_display:
                current_status = en_text
                break
        
        # Tạo dialog
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Đổi trạng thái sân: {court_name}")
        dialog.geometry("400x350")
        dialog.configure(bg='white')
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Title
        tk.Label(dialog, 
                 text=f"ĐỔI TRẠNG THÁI SÂN\n{court_name}",
                 font=('Arial', 14, 'bold'),
                 bg='white').pack(pady=15)
        
        tk.Label(dialog, 
                 text=f"Trạng thái hiện tại: {current_status_display}",
                 font=('Arial', 10),
                 bg='white',
                 fg=self.colors['primary']).pack()
        
        # Status options
        status_frame = tk.Frame(dialog, bg='white')
        status_frame.pack(pady=15)
        
        status_options = [
            (" Có sẵn (available)", "available", "#27ae60"),
            (" Đã đặt (booked)", "booked", "#3498db"),
            (" Bảo trì (maintenance)", "maintenance", "#f39c12"),
            (" Đóng cửa (closed)", "closed", "#e74c3c")
        ]
        
        self.new_status_var = tk.StringVar(value=current_status)
        
        for text, value, color in status_options:
            frame = tk.Frame(status_frame, bg='white')
            frame.pack(fill='x', pady=3)
            
            rb = tk.Radiobutton(frame, 
                               text=text,
                               variable=self.new_status_var,
                               value=value,
                               bg='white',
                               fg=color,
                               font=('Arial', 10),
                               selectcolor='white')
            rb.pack(side='left')
        
        # Buttons
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text=" Hủy", bg=self.colors['danger'], fg='white',
                 command=dialog.destroy, width=10).pack(side='left', padx=10)
        
        tk.Button(button_frame, text=" Xác nhận", bg=self.colors['success'], fg='white',
                 command=lambda: self.change_court_status(court_id, court_name, dialog),
                 width=10).pack(side='right', padx=10)

    def change_court_status(self, court_id, court_name, dialog):
        """Thay đổi trạng thái sân"""
        new_status = self.new_status_var.get()
        
        try:
            success = self.db.update_court_status(court_id, new_status)
            if success:
                messagebox.showinfo("Thành công", 
                                  f" Đã đổi trạng thái sân '{court_name}' thành: {new_status}")
                
                # Refresh data
                self.load_courts()
                self.load_available_courts()
                
                dialog.destroy()
                self.status_var.set(f" Đã đổi trạng thái sân {court_name}")
            else:
                messagebox.showerror("Lỗi", " Không thể đổi trạng thái!")
                
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đổi trạng thái:\n{str(e)}")

    def delete_court(self):
        """Xóa sân"""
        selected = self.court_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn sân để xóa!")
            return
        
        item = self.court_tree.item(selected[0])
        values = item['values']
        court_id = values[0]
        court_name = values[1]
        
        # Kiểm tra booking
        try:
            with self.db.connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE court_id = %s", (court_id,))
                result = cursor.fetchone()
                booking_count = result['count']
                
                if booking_count > 0:
                    messagebox.showwarning("Cảnh báo", 
                        f"Sân '{court_name}' có {booking_count} booking.\n"
                        f"Không thể xóa sân đã có lịch đặt!")
                    return
        except Exception as e:
            print(f"Lỗi kiểm tra booking: {e}")
        
        confirm = messagebox.askyesno("Xác nhận", 
                                     f"Bạn có chắc muốn xóa sân:\n\n '{court_name}'?\n\nThao tác này không thể hoàn tác!")
        if confirm:
            try:
                with self.db.connection.cursor() as cursor:
                    cursor.execute("DELETE FROM courts WHERE id = %s", (court_id,))
                    self.db.connection.commit()
                
                messagebox.showinfo("Thành công", f" Đã xóa sân '{court_name}'!")
                self.load_courts()
                self.load_available_courts()
                self.status_var.set(f" Đã xóa sân: {court_name}")
                
            except Exception as e:
                messagebox.showerror("Lỗi", f" Không thể xóa sân: {str(e)}")
    
    def create_tab2(self):
        """Tab 2: Đặt sân"""
        tab = tk.Frame(self.notebook, bg='white')
        
        # Title
        tk.Label(tab, text="ĐẶT SÂN", font=('Arial', 16, 'bold'),
                bg='white').pack(pady=20)
        
        # Two columns
        main_frame = tk.Frame(tab, bg='white')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left: Booking form
        left_frame = tk.LabelFrame(main_frame, text=" THÔNG TIN ĐẶT SÂN", bg='white', padx=20, pady=20)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="Ngày (YYYY-MM-DD):", bg='white').pack(anchor='w', pady=5)
        self.booking_date_entry = tk.Entry(left_frame, width=25)
        self.booking_date_entry.pack(fill='x', pady=5)
        self.booking_date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        
        tk.Label(left_frame, text="Tên khách hàng:", bg='white').pack(anchor='w', pady=5)
        self.customer_name_entry = tk.Entry(left_frame, width=25)
        self.customer_name_entry.pack(fill='x', pady=5)
        
        tk.Label(left_frame, text="Số điện thoại:", bg='white').pack(anchor='w', pady=5)
        self.customer_phone_entry = tk.Entry(left_frame, width=25)
        self.customer_phone_entry.pack(fill='x', pady=5)
        
        # Time selection
        time_frame = tk.Frame(left_frame, bg='white')
        time_frame.pack(fill='x', pady=10)
        
        tk.Label(time_frame, text="Giờ bắt đầu:", bg='white').pack(side='left', padx=(0, 10))
        self.start_time_combo = ttk.Combobox(time_frame, values=[f"{h:02d}:00" for h in range(6, 22)],
                                           width=10, state="readonly")
        self.start_time_combo.pack(side='left')
        self.start_time_combo.current(2)
        
        tk.Label(time_frame, text="Giờ kết thúc:", bg='white').pack(side='left', padx=(20, 10))
        self.end_time_combo = ttk.Combobox(time_frame, values=[f"{h:02d}:00" for h in range(7, 23)],
                                         width=10, state="readonly")
        self.end_time_combo.pack(side='left')
        self.end_time_combo.current(3)
        
        # Find courts button
        tk.Button(left_frame, text=" TÌM SÂN TRỐNG", bg=self.colors['secondary'], fg='white',
                 command=self.load_available_courts, width=20).pack(pady=20)
        
        # Auto refresh button
        tk.Button(left_frame, text=" Tự động cập nhật", bg=self.colors['warning'], fg='white',
                 command=self.auto_refresh_courts, width=20).pack()
        
        # Right: Available courts
        right_frame = tk.LabelFrame(main_frame, text=" SÂN CÓ SẴN", bg='white', padx=20, pady=20)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Treeview
        columns = ("ID", "Tên sân", "Loại", "Giá/giờ")
        self.available_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=15)
        
        col_widths = [60, 200, 100, 120]
        for idx, col in enumerate(columns):
            self.available_tree.heading(col, text=col)
            self.available_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.available_tree.yview)
        self.available_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.available_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Book button
        tk.Button(right_frame, text=" ĐẶT SÂN", bg=self.colors['success'], fg='white',
                 command=self.book_court, width=20).pack(pady=10)
        
        # Selected court info
        self.selected_court_info = tk.Label(right_frame,
                                           text=" Chọn một sân từ danh sách",
                                           font=('Arial', 9, 'italic'),
                                           bg='white',
                                           fg=self.colors['dark'])
        self.selected_court_info.pack(pady=5)
        
        # Bind selection
        self.available_tree.bind('<<TreeviewSelect>>', self.on_court_select)
        
        return tab
    
    def create_tab3(self):
        """Tab 3: Hội viên"""
        tab = tk.Frame(self.notebook, bg='white')
        
        # Title
        tk.Label(tab, text="👥 QUẢN LÝ HỘI VIÊN", font=('Arial', 16, 'bold'),
                bg='white').pack(pady=20)
        
        # Two columns
        main_frame = tk.Frame(tab, bg='white')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left: Add member form
        left_frame = tk.LabelFrame(main_frame, text=" THÊM HỘI VIÊN", bg='white', padx=20, pady=20)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="Tên hội viên:", bg='white').pack(anchor='w', pady=5)
        self.member_name_entry = tk.Entry(left_frame, width=25)
        self.member_name_entry.pack(fill='x', pady=5)
        
        tk.Label(left_frame, text="Số điện thoại:", bg='white').pack(anchor='w', pady=5)
        self.member_phone_entry = tk.Entry(left_frame, width=25)
        self.member_phone_entry.pack(fill='x', pady=5)
        
        tk.Label(left_frame, text="Email:", bg='white').pack(anchor='w', pady=5)
        self.member_email_entry = tk.Entry(left_frame, width=25)
        self.member_email_entry.pack(fill='x', pady=5)
        
        tk.Label(left_frame, text="Loại hội viên:", bg='white').pack(anchor='w', pady=5)
        self.member_type_combo = ttk.Combobox(left_frame, 
                                            values=["Thường", "VIP", "Premium"],
                                            width=22, state="readonly")
        self.member_type_combo.pack(fill='x', pady=5)
        self.member_type_combo.current(0)
        
        tk.Button(left_frame, text=" THÊM HỘI VIÊN", bg=self.colors['success'], fg='white',
                 command=self.add_member, width=20).pack(pady=20)
        
        # Right: Members list
        right_frame = tk.LabelFrame(main_frame, text=" DANH SÁCH HỘI VIÊN", bg='white', padx=20, pady=20)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Treeview
        columns = ("ID", "Tên", "SĐT", "Email", "Loại", "Ngày hết hạn")
        self.member_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=15)
        
        col_widths = [50, 150, 100, 150, 80, 100]
        for idx, col in enumerate(columns):
            self.member_tree.heading(col, text=col)
            self.member_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.member_tree.yview)
        self.member_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.member_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Action buttons
        action_frame = tk.Frame(right_frame, bg='white')
        action_frame.pack(pady=10)

        btn_font = ('Arial', 9, 'bold')
        btn_padx = 10
        btn_pady = 4
        
        tk.Button(action_frame, 
                text=" LÀM MỚI", 
                bg=self.colors['secondary'], 
                fg='white',
                font=btn_font,
                padx=btn_padx,
                pady=btn_pady,
                command=self.load_members).pack(side='left', padx=8)
        
        tk.Button(action_frame,
                text=" THÊM",
                bg=self.colors['success'],
                fg='white',
                font=btn_font,
                padx=btn_padx,
                pady=btn_pady,
                command=self.add_member).pack(side='left', padx=8)
        
        tk.Button(action_frame,
                text=" XÓA",
                bg=self.colors['danger'],
                fg='white',
                font=btn_font,
                padx=btn_padx,
                pady=btn_pady,
                command=self.delete_member).pack(side='left', padx=8)

        return tab
    
    def create_tab4(self):
        """Tab 4: Danh sách đặt sân"""
        tab = tk.Frame(self.notebook, bg='white')
        
        # Title
        tk.Label(tab, text=" DANH SÁCH ĐẶT SÂN", font=('Arial', 16, 'bold'),
                bg='white').pack(pady=20)
        
        # Filter frame
        filter_frame = tk.Frame(tab, bg='white')
        filter_frame.pack(pady=10)
        
        tk.Label(filter_frame, text="Lọc theo:", bg='white').pack(side='left', padx=5)
        
        self.booking_filter_var = tk.StringVar(value="all")
        tk.Radiobutton(filter_frame, text="Tất cả", variable=self.booking_filter_var,
                      value="all", bg='white', command=self.load_bookings).pack(side='left', padx=10)
        tk.Radiobutton(filter_frame, text="Hôm nay", variable=self.booking_filter_var,
                      value="today", bg='white', command=self.load_bookings).pack(side='left', padx=10)
        
        # Toolbar
        toolbar = tk.Frame(filter_frame, bg='white')
        toolbar.pack(side='left', padx=20)
        
        tk.Button(toolbar, text="Làm mới", bg=self.colors['secondary'], fg='white',
                 command=self.load_bookings).pack(side='left', padx=5)
        
        tk.Button(toolbar, text="Thao tác", bg=self.colors['warning'], fg='white',
                 command=self.show_booking_actions).pack(side='left', padx=5)
        
        # List frame
        list_frame = tk.LabelFrame(tab, text="DANH SÁCH", bg='white', padx=20, pady=20)
        list_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Treeview
        columns = ("ID", "Sân", "Khách", "SĐT", "Ngày", "Giờ", "Thành tiền", "Trạng thái")
        self.booking_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        col_widths = [50, 120, 120, 100, 100, 120, 120, 100]
        for idx, col in enumerate(columns):
            self.booking_tree.heading(col, text=col)
            self.booking_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.booking_tree.yview)
        self.booking_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.booking_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Stats
        self.booking_stats_label = tk.Label(list_frame,
                                           text="Tổng: 0 booking | Doanh thu: 0 VNĐ",
                                           font=('Arial', 10, 'bold'),
                                           bg='white',
                                           fg=self.colors['success'])
        self.booking_stats_label.pack(side='bottom', pady=10)
        
        # Right click context menu
        self.booking_tree.bind("<Button-3>", lambda e: self.show_booking_actions())
        
        return tab
    
    def create_tab5(self):
        """Tab 5: Dashboard"""
        tab = tk.Frame(self.notebook, bg='white')
        
        # Title
        tk.Label(tab, text="DASHBOARD TỔNG QUAN", font=('Arial', 16, 'bold'),
                bg='white').pack(pady=20)
        
        # Date filter
        filter_frame = tk.Frame(tab, bg='white')
        filter_frame.pack(pady=10)
        
        tk.Label(filter_frame, text="Từ:", bg='white').pack(side='left', padx=5)
        self.dash_start_entry = tk.Entry(filter_frame, width=12)
        self.dash_start_entry.pack(side='left', padx=5)
        self.dash_start_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        
        tk.Label(filter_frame, text="Đến:", bg='white').pack(side='left', padx=5)
        self.dash_end_entry = tk.Entry(filter_frame, width=12)
        self.dash_end_entry.pack(side='left', padx=5)
        self.dash_end_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        
        tk.Button(filter_frame, text="CẬP NHẬT", bg=self.colors['secondary'], fg='white',
                 command=self.update_dashboard).pack(side='left', padx=10)
        
        # Export button
        tk.Button(filter_frame, text="XUẤT BÁO CÁO", bg=self.colors['success'], fg='white',
                 command=self.export_report).pack(side='left', padx=10)
        
        # Chart container
        self.chart_frame = tk.Frame(tab, bg='white')
        self.chart_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        return tab
    
    def create_status_bar(self):
        """Tạo status bar"""
        status_frame = tk.Frame(self.main_container, bg=self.colors['light'], height=30)
        status_frame.pack(fill='x', pady=(10, 0))
        status_frame.pack_propagate(False)
        
        # Status label
        self.status_var = tk.StringVar(value="Đang khởi tạo...")
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                               bg=self.colors['light'], fg=self.colors['dark'])
        status_label.pack(side='left', padx=10, pady=5)
    
    def update_time(self):
        """Cập nhật thời gian"""
        current_time = datetime.now().strftime("%H:%M:%S %d/%m/%Y")
        self.time_label.config(text=f"{current_time}")
        self.root.after(1000, self.update_time)
    
    # ==================== CÁC PHƯƠNG THỨC XỬ LÝ ====================
    
    def load_initial_data(self):
        """Load dữ liệu ban đầu"""
        self.load_courts()
        self.load_available_courts()
        self.load_members()
        self.load_bookings()
        self.update_dashboard()
        self.status_var.set("Đã tải toàn bộ dữ liệu")
    
    def add_court(self):
        """Thêm sân mới"""
        name = self.court_name_entry.get().strip()
        court_type = self.court_type_combo.get()
        price_str = self.court_price_entry.get().strip()
        
        if not name or not price_str:
            messagebox.showwarning("Cảnh báo", "Vui lòng điền đầy đủ thông tin!")
            return
        
        try:
            price = float(price_str)
            if price <= 0:
                messagebox.showwarning("Cảnh báo", "Giá phải lớn hơn 0!")
                return
            
            success = self.db.add_court(name, court_type, price)
            if success:
                messagebox.showinfo("Thành công", f" Đã thêm sân '{name}'!")
                
                # Clear form
                self.court_name_entry.delete(0, tk.END)
                self.court_price_entry.delete(0, tk.END)
                self.court_price_entry.insert(0, "150000")
                
                # Refresh
                self.load_courts()
                self.load_available_courts()
                
                self.status_var.set(f" Đã thêm sân: {name}")
            else:
                messagebox.showerror("Lỗi", "Không thể thêm sân!")
                
        except ValueError:
            messagebox.showerror("Lỗi", "Giá tiền không hợp lệ!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể thêm sân: {str(e)}")
    
    def load_courts(self):
        """Load danh sách sân"""
        for item in self.court_tree.get_children():
            self.court_tree.delete(item)
        
        try:
            courts = self.db.get_all_courts()
            for court in courts:
                status = court.get('status', 'available').lower()
                
                status_display_map = {
                    'available': " Có sẵn",
                    'booked': " Đã đặt",
                    'maintenance': " Bảo trì",
                    'closed': " Đóng cửa"
                }
                
                status_display = status_display_map.get(status, f" {status}")
                
                self.court_tree.insert("", tk.END, values=(
                    court['id'],
                    court['name'],
                    court['type'],
                    status_display,
                    f"{float(court['price_per_hour']):,.0f} VNĐ" if court['price_per_hour'] else "0 VNĐ"
                ))
            
            self.status_var.set(f" Đã tải {len(courts)} sân")
            
        except Exception as e:
            print(f"Lỗi load courts: {e}")
    
    def load_available_courts(self):
        """Load sân có sẵn"""
        for item in self.available_tree.get_children():
            self.available_tree.delete(item)
        
        try:
            date_str = self.booking_date_entry.get().strip()
            
            if not date_str:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập ngày đặt!")
                return
            
            # Validate date
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Lỗi", "Ngày không hợp lệ! Định dạng: YYYY-MM-DD")
                return
            
            # Get time if needed
            start_time = self.start_time_combo.get() if hasattr(self, 'start_time_combo') else None
            end_time = self.end_time_combo.get() if hasattr(self, 'end_time_combo') else None
            
            courts = self.db.get_available_courts(date_str, start_time, end_time)
            
            if not courts or len(courts) == 0:
                # Show empty message
                tk.Label(self.available_tree, 
                        text=" Không có sân trống trong khung giờ này",
                        bg='white',
                        fg='gray').place(relx=0.5, rely=0.5, anchor='center')
                self.selected_court_info.config(
                    text="Không có sân trống cho ngày này", 
                    fg=self.colors['warning']
                )
                return
            
            # Clear empty message label if exists
            for widget in self.available_tree.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.destroy()
            
            for court in courts:
                if not court or 'id' not in court:
                    continue
                    
                self.available_tree.insert("", tk.END, values=(
                    court['id'],
                    court.get('name', 'Không tên'),
                    court.get('type', 'Tiêu chuẩn'),
                    f"{float(court.get('price_per_hour', 0)):,.0f} VNĐ"
                ))
            
            self.selected_court_info.config(
                text=f" Tìm thấy {len(courts)} sân trống", 
                fg=self.colors['success']
            )
            self.status_var.set(f" Tìm thấy {len(courts)} sân trống")
            
        except Exception as e:
            print(f"Lỗi load_available_courts: {e}")
            messagebox.showerror("Lỗi", f"Không thể tải danh sách sân: {str(e)}")
    
    def auto_refresh_courts(self):
        """Tự động refresh sân trống"""
        self.load_courts()
        self.load_available_courts()
        self.status_var.set(" Đã tự động cập nhật danh sách sân")
    
    def on_court_select(self, event):
        """Khi chọn sân từ treeview"""
        selected = self.available_tree.selection()
        if selected:
            item = self.available_tree.item(selected[0])
            values = item['values']
            if values and len(values) >= 2:
                self.selected_court_info.config(
                    text=f" Đã chọn: {values[1]}", 
                    fg=self.colors['success']
                )
    
    def book_court(self):
        """Đặt sân"""
        selected = self.available_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn sân từ danh sách!")
            return
        
        item = self.available_tree.item(selected[0])
        values = item['values']
            
        if not values or len(values) < 4:
            messagebox.showerror("Lỗi", "Dữ liệu sân không hợp lệ!")
            return
        
        try:
            court_id = int(values[0])
        except:
            messagebox.showerror("Lỗi", "ID sân không hợp lệ!")
            return
        
        # Get form data
        customer_name = self.customer_name_entry.get().strip()
        phone = self.customer_phone_entry.get().strip()
        booking_date = self.booking_date_entry.get().strip()
        start_time = self.start_time_combo.get()
        end_time = self.end_time_combo.get()
        
        # Validate
        if not all([customer_name, phone, booking_date, start_time, end_time]):
            messagebox.showwarning("Thiếu thông tin", "Vui lòng điền đầy đủ thông tin!")
            return
        
        # Check time
        try:
            start_dt = datetime.strptime(start_time, "%H:%M")
            end_dt = datetime.strptime(end_time, "%H:%M")
            if end_dt <= start_dt:
                messagebox.showwarning("Lỗi", "Giờ kết thúc phải sau giờ bắt đầu!")
                return
        except:
            messagebox.showerror("Lỗi", "Thời gian không hợp lệ!")
            return
        
        try:
            # Confirm
            confirm_msg = f""" XÁC NHẬN ĐẶT SÂN:

 Sân: {values[1]}
 Khách: {customer_name}
 SĐT: {phone}
 Ngày: {booking_date}
 Giờ: {start_time} - {end_time}
 Giá: {values[3]}

Bạn có chắc chắn muốn đặt sân này?
"""
            confirm = messagebox.askyesno("XÁC NHẬN ĐẶT SÂN", confirm_msg)
            
            if confirm:
                success = self.db.book_court(court_id, customer_name, phone, booking_date, 
                                           start_time, end_time)
                if success:
                    messagebox.showinfo("THÀNH CÔNG", " ĐÃ ĐẶT SÂN THÀNH CÔNG!")
                    
                    # Clear form
                    self.customer_name_entry.delete(0, tk.END)
                    self.customer_phone_entry.delete(0, tk.END)
                    
                    # Refresh
                    self.load_courts()
                    self.load_available_courts()
                    self.load_bookings()
                    self.update_dashboard()
                    
                    self.status_var.set(" Đã đặt sân thành công & cập nhật toàn bộ dữ liệu")
                else:
                    messagebox.showerror("LỖI", " Không thể đặt sân!")
                    
        except Exception as e:
            messagebox.showerror("LỖI", f"Không thể đặt sân:\n{str(e)}")
    
    def add_member(self):
        """Thêm hội viên mới"""
        name = self.member_name_entry.get().strip()
        phone = self.member_phone_entry.get().strip()
        email = self.member_email_entry.get().strip()
        membership_type = self.member_type_combo.get()
        
        if not name:
            messagebox.showwarning("Cảnh báo", " Vui lòng nhập tên hội viên!")
            self.member_name_entry.focus_set()
            return
        
        if not phone:
            messagebox.showwarning("Cảnh báo", " Vui lòng nhập số điện thoại!")
            self.member_phone_entry.focus_set()
            return
        
        try:
            success, message = self.db.add_member(name, phone, email, membership_type)
            
            if success:
                messagebox.showinfo("Thành công", f" {message}")
                
                # Clear form
                self.member_name_entry.delete(0, tk.END)
                self.member_phone_entry.delete(0, tk.END)
                self.member_email_entry.delete(0, tk.END)
                
                # Refresh
                self.load_members()
                self.status_var.set(f" {message}")
            else:
                messagebox.showerror("Lỗi", f" {message}")
                
        except Exception as e:
            error_msg = f" Lỗi hệ thống khi thêm hội viên:\n{str(e)[:100]}"
            print(f"Exception: {e}")
            messagebox.showerror("Lỗi hệ thống", error_msg)
    
    def load_members(self):
        """Load danh sách hội viên"""
        for item in self.member_tree.get_children():
            self.member_tree.delete(item)
        
        try:
            members = self.db.get_all_members()
            for member in members:
                self.member_tree.insert("", tk.END, values=(
                    member['id'],
                    member['name'],
                    member['phone'] or '',
                    member['email'] or '',
                    member['membership_type'] or 'Thường',
                    'N/A'
                ))
            self.status_var.set(f" Đã tải {len(members)} hội viên")
        except Exception as e:
            print(f"Lỗi load_members: {e}")

    def delete_member(self):
        """Xóa hội viên"""
        selected = self.member_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn hội viên để xóa!")
            return

        item = self.member_tree.item(selected[0])
        values = item.get('values', [])
        if not values:
            return

        member_id = values[0]
        member_name = values[1] if len(values) > 1 else ''

        confirm = messagebox.askyesno("Xác nhận xóa",
                                      f"Bạn có chắc muốn xóa hội viên:\n\n{member_name} (ID: {member_id})?\n\nThao tác này không thể hoàn tác!")
        if not confirm:
            return

        try:
            success, message = self.db.delete_member(member_id)
            if success:
                messagebox.showinfo("Thành công", f" {message}")
                self.load_members()
                self.status_var.set(f" {message}")
            else:
                messagebox.showerror("Lỗi", f" {message}")

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xóa hội viên: {str(e)}")
    
    def load_bookings(self):
        """Load danh sách đặt sân"""
        for item in self.booking_tree.get_children():
            self.booking_tree.delete(item)
        
        try:
            if self.booking_filter_var.get() == "today":
                bookings = self.db.get_today_bookings()
                filter_text = " (Hôm nay)"
            else:
                bookings = self.db.get_all_bookings()
                filter_text = " (Tất cả)"
            
            total_revenue = 0
            for booking in bookings:
                total_price = float(booking['total_price']) if booking['total_price'] else 0
                total_revenue += total_price
                
                self.booking_tree.insert("", tk.END, values=(
                    booking['id'],
                    booking.get('court_name', 'N/A'),
                    booking['customer_name'],
                    booking['phone'],
                    booking['booking_date'],
                    f"{booking['start_time']} - {booking['end_time']}",
                    f"{total_price:,.0f} VNĐ",
                    " Đã xác nhận" if booking['status'] == 'confirmed' else booking['status']
                ))
            
            # Update stats
            self.booking_stats_label.config(
                text=f"Tổng: {len(bookings)} booking{filter_text} | Doanh thu: {total_revenue:,.0f} VNĐ"
            )
            
            self.status_var.set(f" Đã tải {len(bookings)} booking{filter_text}")
            
        except Exception as e:
            print(f"Lỗi load_bookings: {e}")
    
    def show_booking_actions(self):
        """Hiển thị menu thao tác với booking"""
        selected = self.booking_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn booking từ danh sách!")
            return
        
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label=" Sửa booking", command=self.edit_booking)
        menu.add_command(label=" Xóa booking", command=self.delete_booking)
        menu.add_separator()
        menu.add_command(label=" Xem chi tiết", command=self.view_booking_details)
        
        try:
            menu.tk_popup(self.root.winfo_pointerx(), self.root.winfo_pointery())
        finally:
            menu.grab_release()
    
    def edit_booking(self):
        """Sửa booking (placeholder)"""
        messagebox.showinfo("Thông báo", "Chức năng đang được phát triển")
    
    def delete_booking(self):
        """Xóa booking"""
        selected = self.booking_tree.selection()
        if not selected:
            return
        
        item = self.booking_tree.item(selected[0])
        values = item['values']
        
        if not values:
            return
        
        booking_id = values[0]
        court_name = values[1]
        customer_name = values[2]
        
        confirm = messagebox.askyesno("Xác nhận xóa", 
            f"Bạn có chắc muốn xóa booking?\n\n"
            f" Sân: {court_name}\n"
            f" Khách: {customer_name}\n\n"
            f"Sân sẽ được chuyển về trạng thái 'Có sẵn'.")
        
        if confirm:
            try:
                with self.db.connection.cursor() as cursor:
                    cursor.execute("SELECT court_id FROM bookings WHERE id = %s", (booking_id,))
                    result = cursor.fetchone()
                    
                    if result:
                        court_id = result['court_id']
                        cursor.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))
                        cursor.execute("UPDATE courts SET status = 'available' WHERE id = %s", (court_id,))
                        self.db.connection.commit()
                
                messagebox.showinfo("Thành công", " Đã xóa booking!")
                self.load_bookings()
                self.load_courts()
                self.load_available_courts()
                self.update_dashboard()
                
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể xóa booking: {str(e)}")
    
    def view_booking_details(self):
        """Xem chi tiết booking"""
        selected = self.booking_tree.selection()
        if not selected:
            return
        
        item = self.booking_tree.item(selected[0])
        values = item['values']
        
        if not values or len(values) < 8:
            return
        
        details = f""" CHI TIẾT BOOKING

 Mã booking: #{values[0]}
 Sân: {values[1]}
 Khách hàng: {values[2]}
 Số điện thoại: {values[3]}
 Ngày đặt: {values[4]}
 Thời gian: {values[5]}
 Thành tiền: {values[6]}
 Trạng thái: {values[7] if len(values) > 7 else 'confirmed'}
        """
        
        messagebox.showinfo("Chi tiết Booking", details)
    
    def update_dashboard(self):
        """Cập nhật dashboard"""
        # Clean up old figure
        if self.current_figure:
            plt.close(self.current_figure)
            self.current_figure = None
        
        # Clear widgets
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        try:
            start_date = self.dash_start_entry.get().strip()
            end_date = self.dash_end_entry.get().strip()
            
            if not start_date or not end_date:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ ngày!")
                return
            
            df = self.db.get_revenue_summary(start_date, end_date)
            
            if df.empty:
                empty_frame = tk.Frame(self.chart_frame, bg='white')
                empty_frame.pack(fill='both', expand=True, pady=100)
                
                tk.Label(empty_frame,
                        text=" KHÔNG CÓ DỮ LIỆU",
                        font=('Arial', 16, 'bold'),
                        bg='white',
                        fg='#7f8c8d').pack(pady=10)
                
                tk.Label(empty_frame,
                        text=f"Trong khoảng thời gian: {start_date} đến {end_date}",
                        font=('Arial', 11),
                        bg='white',
                        fg='#95a5a6').pack()
                
                tk.Label(empty_frame,
                        text="Vui lòng thêm dữ liệu booking hoặc chọn khoảng thời gian khác",
                        font=('Arial', 10, 'italic'),
                        bg='white',
                        fg='#bdc3c7').pack(pady=20)
                
                self.status_var.set(f" Không có dữ liệu từ {start_date} đến {end_date}")
                return
            
            # Get data from DataFrame
            dates = pd.to_datetime(df['booking_date']).dt.strftime('%d/%m')
            revenue = pd.to_numeric(df['daily_revenue'], errors='coerce').fillna(0)
            bookings = pd.to_numeric(df['total_bookings'], errors='coerce').fillna(0)
            
            # Create figure
            fig = Figure(figsize=(13, 9), dpi=100)
            fig.patch.set_facecolor('#f8f9fa')
            self.current_figure = fig
            
            # Chart 3: Revenue distribution (Pie chart)
            ax3 = fig.add_subplot(223)
            if len(dates) > 0:
                if len(df) <= 8:
                    pie_labels = dates
                    pie_values = revenue
                else:
                    pie_labels = ['7 ngày đầu', 'Các ngày còn lại']
                    first_week = revenue.iloc[:7].sum() if len(revenue) >= 7 else revenue.sum()
                    rest = revenue.iloc[7:].sum() if len(revenue) > 7 else 0
                    pie_values = [first_week, rest]
                
                colors = plt.cm.Set3(np.linspace(0, 1, len(pie_labels)))
                wedges, texts, autotexts = ax3.pie(pie_values, labels=pie_labels, autopct='%1.1f%%',
                                                 startangle=90, colors=colors, textprops={'fontsize': 9})
                ax3.set_title(' PHÂN BỐ DOANH THU', fontsize=12, fontweight='bold', pad=15)
            
            # Chart 4: Summary (Horizontal bar)
            ax4 = fig.add_subplot(224)
            metrics = ['Tổng doanh thu', 'Tổng lượt đặt', 'Doanh thu TB/ngày', 'Lượt đặt TB/ngày']
            total_revenue = revenue.sum()
            total_bookings = bookings.sum()
            avg_revenue = total_revenue / len(df) if len(df) > 0 else 0
            avg_bookings = total_bookings / len(df) if len(df) > 0 else 0
            
            values = [total_revenue, total_bookings, avg_revenue, avg_bookings]
            colors_bar = ['#3498db', '#2ecc71', '#9b59b6', '#e67e22']
            
            y_pos = np.arange(len(metrics))
            bars4 = ax4.barh(y_pos, values, color=colors_bar, alpha=0.85, edgecolor='white')
            ax4.set_yticks(y_pos)
            ax4.set_yticklabels(metrics, fontsize=10)
            ax4.set_title(' TỔNG HỢP CHỈ SỐ', fontsize=12, fontweight='bold', pad=15)
            ax4.set_facecolor('#f8f9fa')
            
            for bar, value in zip(bars4, values):
                width = bar.get_width()
                if width > 0:
                    display_value = f'{value:,.0f}'
                    ax4.text(width + width*0.01, bar.get_y() + bar.get_height()/2,
                           display_value, va='center', fontsize=9, fontweight='bold')
            
            fig.tight_layout()
            
            # Embed chart
            canvas = FigureCanvasTkAgg(fig, self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
            # Summary card
            summary_frame = tk.Frame(self.chart_frame, bg='white', relief='raised', borderwidth=1)
            summary_frame.pack(fill='x', padx=20, pady=10)
            
            summary_text = f"""
 BÁO CÁO TỪ {start_date} ĐÉN {end_date}
-  Số ngày có dữ liệu: {len(df)}
-  Tổng doanh thu: {total_revenue:,.0f} VNĐ
-  Tổng lượt đặt: {int(total_bookings)}
-  Doanh thu trung bình/ngày: {avg_revenue:,.0f} VNĐ
-  Lượt đặt trung bình/ngày: {avg_bookings:.1f}
"""
            
            summary_label = tk.Label(summary_frame,
                                    text=summary_text,
                                    font=('Arial', 10),
                                    bg='white',
                                    fg=self.colors['dark'],
                                    justify='left')
            summary_label.pack(padx=10, pady=10)
            
            self.status_var.set(f" Đã cập nhật dashboard ({len(df)} ngày)")
            
        except Exception as e:
            print(f"Lỗi dashboard: {e}")
            import traceback
            traceback.print_exc()
            
            error_frame = tk.Frame(self.chart_frame, bg='white')
            error_frame.pack(fill='both', expand=True, pady=50)
            
            tk.Label(error_frame,
                    text=" LỖI KHI TẢI DASHBOARD",
                    font=('Arial', 14, 'bold'),
                    bg='white',
                    fg=self.colors['danger']).pack(pady=10)
            
            tk.Label(error_frame,
                    text=str(e)[:100] + "..." if len(str(e)) > 100 else str(e),
                    font=('Arial', 10),
                    bg='white',
                    fg='#7f8c8d',
                    wraplength=500).pack(pady=10)
    
    def export_report(self):
        """Xuất báo cáo đơn giản"""
        try:
            start_date = self.dash_start_entry.get().strip()
            end_date = self.dash_end_entry.get().strip()
            
            df = self.db.get_revenue_summary(start_date, end_date)
            
            if df.empty:
                messagebox.showwarning("Cảnh báo", "Không có dữ liệu để xuất báo cáo!")
                return
            
            # Create text file
            filename = f"bao_cao_{date.today().strftime('%Y%m%d')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 50 + "\n")
                f.write("BÁO CÁO DOANH THU SÂN PICKLEBALL\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Thời gian: {start_date} đến {end_date}\n")
                f.write(f"Ngày xuất báo cáo: {date.today().strftime('%d/%m/%Y')}\n\n")
                f.write("-" * 50 + "\n")
                f.write("CHI TIẾT THEO NGÀY:\n")
                f.write("-" * 50 + "\n")

                for _, row in df.iterrows():
                    bookings_val = int(row['total_bookings'])
                    revenue_val = float(row['daily_revenue'])
                    f.write(f"• Ngày {row['booking_date']}: {bookings_val} lượt đặt - {revenue_val:,.0f} VNĐ\n")
                
                f.write("\n" + "-" * 50 + "\n")
                f.write("TỔNG HỢP:\n")
                f.write("-" * 50 + "\n")
                f.write(f"• Tổng số ngày: {len(df)}\n")
                
                total_bookings = df['total_bookings'].sum()
                total_revenue = df['daily_revenue'].sum()
                
                f.write(f"• Tổng lượt đặt: {int(total_bookings)}\n")
                f.write(f"• Tổng doanh thu: {total_revenue:,.0f} VNĐ\n")
                avg_rev = (total_revenue/len(df)) if len(df) > 0 else 0
                f.write(f"• Doanh thu trung bình/ngày: {avg_rev:,.0f} VNĐ\n")
                f.write("\n" + "=" * 50)
            
            messagebox.showinfo("Thành công", f" Đã xuất báo cáo thành công!\nFile: {filename}")
            self.status_var.set(f" Đã xuất báo cáo: {filename}")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xuất báo cáo:\n{str(e)}")


# ==================== CHẠY ỨNG DỤNG ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = PickleballApp(root)
    root.mainloop()
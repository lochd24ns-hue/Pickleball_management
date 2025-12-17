import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from database import DatabaseManager


class PickleballApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Quản Lý Sân Pickleball")
        self.root.geometry("1100x750")
        
        # Tạo style
        self.setup_styles()
        
        # Kết nối database
        try:
            self.db = DatabaseManager()
        except Exception as e:
            messagebox.showerror("Lỗi Database", f"Không thể kết nối database:\n{e}")
            self.root.destroy()
            return
        
        # Tạo notebook (tab)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tạo các tab
        self.create_court_tab()      # Tab 1: Quản lý sân
        self.create_booking_tab()    # Tab 2: Đặt sân
        self.create_member_tab()     # Tab 3: Hội viên
        self.create_report_tab()     # Tab 4: Báo cáo
        self.create_dashboard_tab()  # Tab 5: Dashboard
        
        # Load dữ liệu ban đầu
        self.load_courts()
        self.load_available_courts()
        
        print("✅ Ứng dụng đã sẵn sàng!")
    
    def setup_styles(self):
        """Tạo style cho ứng dụng"""
        style = ttk.Style()
        style.configure('Title.TLabel', font=('Arial', 14, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Accent.TButton', font=('Arial', 10, 'bold'))
        
        # Treeview style
        style.configure("Treeview", 
                       background="#FFFFFF",
                       foreground="black",
                       rowheight=25,
                       fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading", 
                       font=('Arial', 10, 'bold'),
                       background="#4CAF50",
                       foreground="white")
        style.map('Treeview', background=[('selected', '#2196F3')])
    
    # ==================== TAB 1: QUẢN LÝ SÂN ====================
    def create_court_tab(self):
        self.court_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.court_tab, text='🏸 Quản lý Sân')
        
        # Frame thêm sân mới
        add_frame = ttk.LabelFrame(self.court_tab, text="THÊM SÂN MỚI", padding=15)
        add_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        # Grid layout
        ttk.Label(add_frame, text="Tên sân:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.court_name = ttk.Entry(add_frame, width=35)
        self.court_name.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Loại sân:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.court_type = ttk.Combobox(add_frame, values=["Tiêu chuẩn", "VIP", "Cao cấp"], 
                                      state="readonly", width=32)
        self.court_type.grid(row=1, column=1, padx=5, pady=5)
        self.court_type.current(0)
        
        ttk.Label(add_frame, text="Giá mỗi giờ (VNĐ):").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.court_price = ttk.Entry(add_frame, width=35)
        self.court_price.grid(row=2, column=1, padx=5, pady=5)
        self.court_price.insert(0, "150000")
        
        # Nút thêm
        btn_frame = ttk.Frame(add_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(btn_frame, text="➕ Thêm sân", command=self.add_court, 
                  style='Accent.TButton', width=20).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="🔄 Làm mới", command=self.load_courts).pack(side='left', padx=5)
        
        # Danh sách sân
        list_frame = ttk.LabelFrame(self.court_tab, text="DANH SÁCH SÂN", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Treeview
        columns = ("ID", "Tên sân", "Loại", "Trạng thái", "Giá/giờ (VNĐ)")
        self.court_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        # Cấu hình cột
        col_widths = [50, 200, 100, 100, 120]
        for idx, col in enumerate(columns):
            self.court_tree.heading(col, text=col)
            self.court_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.court_tree.yview)
        self.court_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.court_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def add_court(self):
        """Thêm sân mới"""
        name = self.court_name.get().strip()
        court_type = self.court_type.get()
        price_str = self.court_price.get().strip()
        
        if not name or not price_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng điền đầy đủ tên sân và giá!")
            return
        
        try:
            price = float(price_str)
            if price <= 0:
                messagebox.showwarning("Giá không hợp lệ", "Giá phải lớn hơn 0!")
                return
            
            self.db.add_court(name, court_type, price)
            messagebox.showinfo("Thành công", f"Đã thêm sân '{name}' thành công!")
            
            # Clear form
            self.court_name.delete(0, tk.END)
            self.court_price.delete(0, tk.END)
            self.court_price.insert(0, "150000")
            
            # Refresh
            self.load_courts()
            self.load_available_courts()
            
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
                price = float(court['price_per_hour']) if court['price_per_hour'] else 0
                status = court['status'] if court['status'] else 'available'
                
                self.court_tree.insert("", tk.END, values=(
                    court['id'],
                    court['name'],
                    court['type'],
                    status,
                    f"{price:,.0f}"
                ))
        except Exception as e:
            print(f"Lỗi load courts: {e}")
    
    # ==================== TAB 2: ĐẶT SÂN ====================
    def create_booking_tab(self):
        self.booking_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.booking_tab, text='📅 Đặt sân')
        
        # LEFT FRAME: Thông tin đặt sân
        left_frame = ttk.Frame(self.booking_tab)
        left_frame.pack(side='left', fill='both', padx=(10, 5), pady=10, expand=True)
        
        info_frame = ttk.LabelFrame(left_frame, text="THÔNG TIN ĐẶT SÂN", padding=15)
        info_frame.pack(fill='x', pady=(0, 10))
        
        # Form nhập liệu
        row = 0
        ttk.Label(info_frame, text="Ngày đặt (YYYY-MM-DD):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        self.booking_date_entry = ttk.Entry(info_frame, width=25)
        self.booking_date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        self.booking_date_entry.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        
        ttk.Label(info_frame, text="Tên khách hàng:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        self.customer_name_entry = ttk.Entry(info_frame, width=25)
        self.customer_name_entry.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        
        ttk.Label(info_frame, text="Số điện thoại:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        self.customer_phone_entry = ttk.Entry(info_frame, width=25)
        self.customer_phone_entry.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        
        ttk.Label(info_frame, text="Giờ bắt đầu:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        self.start_time_combo = ttk.Combobox(info_frame, values=[f"{h:02d}:00" for h in range(6, 22)], 
                                          width=22, state="readonly")
        self.start_time_combo.grid(row=row, column=1, padx=5, pady=5)
        self.start_time_combo.current(2)  # 08:00
        row += 1
        
        ttk.Label(info_frame, text="Giờ kết thúc:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        self.end_time_combo = ttk.Combobox(info_frame, values=[f"{h:02d}:00" for h in range(7, 23)], 
                                        width=22, state="readonly")
        self.end_time_combo.grid(row=row, column=1, padx=5, pady=5)
        self.end_time_combo.current(3)  # 09:00
        row += 1
        
        # Nút refresh theo ngày
        ttk.Button(info_frame, text="🔍 Tìm sân trống", 
                  command=self.load_available_courts).grid(row=row, column=0, columnspan=2, pady=10)
        
        # RIGHT FRAME: Danh sách sân trống
        right_frame = ttk.Frame(self.booking_tab)
        right_frame.pack(side='right', fill='both', padx=(5, 10), pady=10, expand=True)
        
        court_frame = ttk.LabelFrame(right_frame, text="SÂN CÓ SẴN", padding=10)
        court_frame.pack(fill='both', expand=True)
        
        # Treeview sân trống
        columns = ("ID", "Tên sân", "Loại", "Giá/giờ (VNĐ)")
        self.available_tree = ttk.Treeview(court_frame, columns=columns, show='headings', height=15)
        
        col_widths = [50, 200, 100, 120]
        for idx, col in enumerate(columns):
            self.available_tree.heading(col, text=col)
            self.available_tree.column(col, width=col_widths[idx], anchor='center')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(court_frame, orient='vertical', command=self.available_tree.yview)
        self.available_tree.configure(yscrollcommand=scrollbar.set)
        
        # Nút đặt sân
        button_frame = ttk.Frame(court_frame)
        button_frame.pack(side='bottom', fill='x', pady=5)
        
        ttk.Button(button_frame, text="✅ Đặt sân đã chọn", 
                  command=self.book_court, style='Accent.TButton').pack(side='left', padx=5)
        ttk.Button(button_frame, text="🔄 Làm mới", 
                  command=self.load_available_courts).pack(side='left', padx=5)
        
        # Layout treeview
        self.available_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Hiển thị sân đã chọn
        self.selected_court_label = ttk.Label(court_frame, text="Chưa chọn sân", 
                                             font=('Arial', 10, 'italic'))
        self.selected_court_label.pack(side='bottom', pady=5)
        
        # Bind selection event
        self.available_tree.bind('<<TreeviewSelect>>', self.on_court_select)
    
    def load_available_courts(self):
        """Load sân có sẵn"""
        # Xóa dữ liệu cũ
        for item in self.available_tree.get_children():
            self.available_tree.delete(item)
        
        try:
            date_str = self.booking_date_entry.get().strip()
            
            if not date_str:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập ngày đặt!")
                return
            
            courts = self.db.get_available_courts(date_str)
            
            if not courts:
                self.available_tree.insert("", tk.END, values=("", "Không có sân trống", "", ""))
                return
            
            for court in courts:
                try:
                    # Kiểm tra dữ liệu hợp lệ
                    if not isinstance(court, dict):
                        continue
                    
                    court_id = court.get('id', 0)
                    if court_id == 'id':  # Skip header
                        continue
                    
                    name = court.get('name', 'Không tên')
                    court_type = court.get('type', 'Tiêu chuẩn')
                    price = float(court.get('price_per_hour', 0))
                    
                    self.available_tree.insert("", tk.END, values=(
                        court_id,
                        name,
                        court_type,
                        f"{price:,.0f}"
                    ))
                except Exception as e:
                    print(f"Lỗi thêm sân vào treeview: {e}")
                    continue
                    
        except Exception as e:
            print(f"Lỗi load_available_courts: {e}")
            self.available_tree.insert("", tk.END, values=("", f"Lỗi: {str(e)}", "", ""))
    
    def on_court_select(self, event):
        """Khi chọn sân từ treeview"""
        selected = self.available_tree.selection()
        if selected:
            item = self.available_tree.item(selected[0])
            values = item['values']
            if values and len(values) >= 2:
                self.selected_court_label.config(text=f"Đã chọn: {values[1]}")
    
    def book_court(self):
        """Xử lý đặt sân"""
        # Kiểm tra chọn sân
        selected = self.available_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn sân từ danh sách!")
            return
        
        # Lấy thông tin sân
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
            
        court_name = values[1]
        
        # Lấy thông tin từ form
        customer_name = self.customer_name_entry.get().strip()
        phone = self.customer_phone_entry.get().strip()
        booking_date = self.booking_date_entry.get().strip()
        start_time_str = self.start_time_combo.get()
        end_time_str = self.end_time_combo.get()
        
        # Validate
        if not all([customer_name, phone, booking_date, start_time_str, end_time_str]):
            messagebox.showwarning("Thiếu thông tin", "Vui lòng điền đầy đủ thông tin!")
            return
        
        try:
            # Chuyển đổi thời gian
            start_time = datetime.strptime(start_time_str, "%H:%M").time()
            end_time = datetime.strptime(end_time_str, "%H:%M").time()
            
            # Kiểm tra thời gian
            if end_time <= start_time:
                messagebox.showwarning("Lỗi", "Giờ kết thúc phải sau giờ bắt đầu!")
                return
            
            # Xác nhận
            confirm_msg = f"""
Xác nhận đặt sân:
• Sân: {court_name}
• Khách: {customer_name}
• SĐT: {phone}
• Ngày: {booking_date}
• Thời gian: {start_time_str} - {end_time_str}
"""
            confirm = messagebox.askyesno("Xác nhận đặt sân", confirm_msg)
            
            if confirm:
                self.db.book_court(court_id, customer_name, phone, booking_date, 
                                 start_time, end_time)
                
                messagebox.showinfo("Thành công", "✅ Đã đặt sân thành công!")
                
                # Clear form
                self.customer_name_entry.delete(0, tk.END)
                self.customer_phone_entry.delete(0, tk.END)
                self.selected_court_label.config(text="Chưa chọn sân")
                
                # Refresh
                self.load_courts()
                self.load_available_courts()
                
        except ValueError as e:
            messagebox.showerror("Lỗi", f"Dữ liệu không hợp lệ: {str(e)}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể đặt sân: {str(e)}")
    
    # ==================== TAB 3: HỘI VIÊN ====================
    def create_member_tab(self):
        self.member_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.member_tab, text='👥 Hội viên')
        
        # Frame thêm hội viên
        add_frame = ttk.LabelFrame(self.member_tab, text="THÊM HỘI VIÊN", padding=15)
        add_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        ttk.Label(add_frame, text="Tên hội viên:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.member_name = ttk.Entry(add_frame, width=30)
        self.member_name.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Số điện thoại:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.member_phone = ttk.Entry(add_frame, width=30)
        self.member_phone.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Email:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.member_email = ttk.Entry(add_frame, width=30)
        self.member_email.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(add_frame, text="Loại hội viên:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.member_type = ttk.Combobox(add_frame, values=["Thường", "VIP", "Premium"], 
                                       state="readonly", width=27)
        self.member_type.grid(row=3, column=1, padx=5, pady=5)
        self.member_type.current(0)
        
        ttk.Button(add_frame, text="➕ Thêm hội viên", command=self.add_member).grid(
            row=4, column=0, columnspan=2, pady=10)
        
        # Danh sách hội viên
        list_frame = ttk.LabelFrame(self.member_tab, text="DANH SÁCH HỘI VIÊN", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Text widget để hiển thị
        self.member_text = scrolledtext.ScrolledText(list_frame, width=80, height=15)
        self.member_text.pack(fill='both', expand=True)
        
        ttk.Button(list_frame, text="🔄 Tải danh sách", 
                  command=self.load_members).pack(pady=5)
    
    def add_member(self):
        """Thêm hội viên mới"""
        name = self.member_name.get().strip()
        phone = self.member_phone.get().strip()
        email = self.member_email.get().strip()
        member_type = self.member_type.get()
        
        if not name:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên hội viên!")
            return
        
        try:
            success = self.db.add_member(name, phone, email, member_type)
            if success:
                messagebox.showinfo("Thành công", f"Đã thêm hội viên '{name}'!")
                
                # Clear form
                self.member_name.delete(0, tk.END)
                self.member_phone.delete(0, tk.END)
                self.member_email.delete(0, tk.END)
                
                # Refresh
                self.load_members()
            else:
                messagebox.showerror("Lỗi", "Không thể thêm hội viên!")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể thêm hội viên: {str(e)}")
    
    def load_members(self):
        """Load danh sách hội viên"""
        self.member_text.delete(1.0, tk.END)
        
        try:
            members = self.db.get_members()
            
            if not members:
                self.member_text.insert(tk.END, "Chưa có hội viên nào!")
                return
            
            header = f"{'ID':<5} {'Tên':<25} {'SĐT':<15} {'Email':<25} {'Loại':<10}\n"
            self.member_text.insert(tk.END, header)
            self.member_text.insert(tk.END, "="*80 + "\n")
            
            for member in members:
                line = f"{member['id']:<5} {member['name']:<25} {member['phone'] or '':<15} "
                line += f"{member['email'] or '':<25} {member['membership_type'] or '':<10}\n"
                self.member_text.insert(tk.END, line)
                
        except Exception as e:
            self.member_text.insert(tk.END, f"Lỗi: {str(e)}")
    
    # ==================== TAB 4: BÁO CÁO ====================
    def create_report_tab(self):
        self.report_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.report_tab, text='📊 Báo cáo')
        
        # Frame điều khiển
        control_frame = ttk.LabelFrame(self.report_tab, text="TÙY CHỌN BÁO CÁO", padding=15)
        control_frame.pack(fill='x', padx=10, pady=(10, 5))
        
        ttk.Label(control_frame, text="Từ ngày (YYYY-MM-DD):").grid(row=0, column=0, padx=5, pady=5)
        self.start_date = ttk.Entry(control_frame, width=15)
        self.start_date.grid(row=0, column=1, padx=5, pady=5)
        self.start_date.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Label(control_frame, text="Đến ngày (YYYY-MM-DD):").grid(row=0, column=2, padx=5, pady=5)
        self.end_date = ttk.Entry(control_frame, width=15)
        self.end_date.grid(row=0, column=3, padx=5, pady=5)
        self.end_date.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Button(control_frame, text="📄 Xem báo cáo", 
                  command=self.generate_report).grid(row=0, column=4, padx=10, pady=5)
        
        # Frame hiển thị báo cáo
        report_frame = ttk.LabelFrame(self.report_tab, text="BÁO CÁO ĐẶT SÂN", padding=10)
        report_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Text widget hiển thị báo cáo
        self.report_text = scrolledtext.ScrolledText(report_frame, width=100, height=20)
        self.report_text.pack(fill='both', expand=True)
    
    def generate_report(self):
        """Tạo báo cáo"""
        self.report_text.delete(1.0, tk.END)
        
        try:
            start_date = self.start_date.get().strip()
            end_date = self.end_date.get().strip()
            
            if not start_date or not end_date:
                messagebox.showwarning("Cảnh báo", "Vui lòng nhập đầy đủ ngày!")
                return
            
            # Lấy dữ liệu booking
            bookings = self.db.get_bookings(start_date, end_date)
            
            if not bookings:
                self.report_text.insert(tk.END, f"Không có đặt sân nào từ {start_date} đến {end_date}")
                return
            
            # Hiển thị báo cáo
            total_revenue = 0
            self.report_text.insert(tk.END, f"BÁO CÁO ĐẶT SÂN\n")
            self.report_text.insert(tk.END, f"Từ: {start_date} đến {end_date}\n")
            self.report_text.insert(tk.END, "="*80 + "\n\n")
            
            for booking in bookings:
                total_price = float(booking['total_price']) if booking['total_price'] else 0
                total_revenue += total_price
                
                report_line = f"• Mã: {booking['id']} | Sân: {booking['court_name']} | "
                report_line += f"Khách: {booking['customer_name']} | "
                report_line += f"Ngày: {booking['booking_date']} | "
                report_line += f"Giờ: {booking['start_time']}-{booking['end_time']} | "
                report_line += f"Tổng: {total_price:,.0f} VNĐ\n"
                
                self.report_text.insert(tk.END, report_line)
            
            self.report_text.insert(tk.END, "\n" + "="*80 + "\n")
            self.report_text.insert(tk.END, f"Tổng số lượt đặt: {len(bookings)}\n")
            self.report_text.insert(tk.END, f"Tổng doanh thu: {total_revenue:,.0f} VNĐ\n")
            
        except Exception as e:
            self.report_text.insert(tk.END, f"Lỗi tạo báo cáo: {str(e)}")
    
    # ==================== TAB 5: DASHBOARD ====================
    def create_dashboard_tab(self):
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_tab, text='📈 Dashboard')
        
        # Frame control
        control_frame = ttk.Frame(self.dashboard_tab)
        control_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(control_frame, text="Từ ngày:").pack(side='left', padx=5)
        self.dash_start = ttk.Entry(control_frame, width=12)
        self.dash_start.pack(side='left', padx=5)
        self.dash_start.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Label(control_frame, text="Đến ngày:").pack(side='left', padx=5)
        self.dash_end = ttk.Entry(control_frame, width=12)
        self.dash_end.pack(side='left', padx=5)
        self.dash_end.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Button(control_frame, text="🔄 Cập nhật", 
                  command=self.update_dashboard).pack(side='left', padx=10)
        
        # Frame chứa biểu đồ
        self.chart_frame = ttk.Frame(self.dashboard_tab)
        self.chart_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Tạo biểu đồ ban đầu
        self.update_dashboard()
    
    def update_dashboard(self):
        """Cập nhật dashboard"""
        # Xóa biểu đồ cũ
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        try:
            start_date = self.dash_start.get().strip()
            end_date = self.dash_end.get().strip()
            
            df = self.db.get_revenue_summary(start_date, end_date)
            
            if df.empty:
                # Hiển thị thông báo
                label = tk.Label(self.chart_frame, text="Không có dữ liệu trong khoảng thời gian này", 
                               font=('Arial', 12))
                label.pack(pady=50)
                return
            
            # Tạo figure với 2 biểu đồ
            fig = Figure(figsize=(12, 8), dpi=100)
            
            # Biểu đồ 1: Doanh thu
            ax1 = fig.add_subplot(221)
            dates = df['booking_date'].astype(str)
            revenue = df['daily_revenue']
            ax1.bar(dates, revenue, color='#4CAF50')
            ax1.set_xlabel('Ngày')
            ax1.set_ylabel('Doanh thu (VNĐ)')
            ax1.set_title('DOANH THU THEO NGÀY', fontweight='bold')
            ax1.tick_params(axis='x', rotation=45)
            ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            
            # Biểu đồ 2: Số lượt đặt
            ax2 = fig.add_subplot(222)
            bookings = df['total_bookings']
            ax2.plot(dates, bookings, marker='o', color='#2196F3', linewidth=2)
            ax2.set_xlabel('Ngày')
            ax2.set_ylabel('Số lượt đặt')
            ax2.set_title('SỐ LƯỢT ĐẶT', fontweight='bold')
            ax2.tick_params(axis='x', rotation=45)
            ax2.grid(True, alpha=0.3)
            
            # Biểu đồ 3: Pie chart phân bố
            ax3 = fig.add_subplot(223)
            ax3.pie(bookings, labels=dates, autopct='%1.1f%%', startangle=90, 
                   colors=plt.cm.Set3.colors)
            ax3.set_title('PHÂN BỐ LƯỢT ĐẶT', fontweight='bold')
            
            # Biểu đồ 4: Tổng doanh thu
            ax4 = fig.add_subplot(224)
            total_revenue = revenue.sum()
            total_bookings = bookings.sum()
            
            metrics = ['Tổng doanh thu', 'Tổng lượt đặt', 'Doanh thu TB/ngày']
            values = [total_revenue, total_bookings, total_revenue/len(df) if len(df) > 0 else 0]
            colors = ['#4CAF50', '#2196F3', '#FF9800']
            
            bars = ax4.bar(metrics, values, color=colors)
            ax4.set_title('TỔNG HỢP', fontweight='bold')
            ax4.set_ylabel('Giá trị')
            ax4.tick_params(axis='x', rotation=15)
            
            # Hiển thị giá trị trên cột
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Nhúng vào tkinter
            canvas = FigureCanvasTkAgg(fig, self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            print(f"Lỗi dashboard: {e}")
            label = tk.Label(self.chart_frame, text=f"Lỗi: {str(e)}", fg='red')
            label.pack(pady=50)


# ==================== CHẠY ỨNG DỤNG ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = PickleballApp(root)
    root.mainloop()
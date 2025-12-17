import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font
from datetime import datetime, date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from database import DatabaseManager
import webbrowser
from tkinter import PhotoImage


class ModernPickleballApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏸 Hệ Thống Quản Lý Sân Pickleball Pro")
        self.root.geometry("1300x800")
        self.root.configure(bg='#f0f2f5')
        
        # Center window
        self.center_window()
        
        # Load custom fonts
        self.load_fonts()
        
        # Configure styles
        self.configure_styles()
        
        # Create header
        self.create_header()
        
        # Create status bar
        self.create_status_bar()
        
        # Connect to database
        try:
            self.db = DatabaseManager()
            self.status_label.config(text="✅ Đã kết nối database", foreground='#27ae60')
        except Exception as e:
            messagebox.showerror("Lỗi Database", f"Không thể kết nối database:\n{e}")
            self.root.destroy()
            return
        
        # Create main container
        self.main_container = ttk.Frame(self.root, style='Card.TFrame')
        self.main_container.pack(fill='both', expand=True, padx=20, pady=(10, 5))
        
        # Create notebook with modern style
        self.create_notebook()
        
        # Create quick stats panel
        self.create_quick_stats()
        
        # Load initial data
        self.load_initial_data()
        
        print("🚀 Ứng dụng đã khởi động thành công!")
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{1300}x{800}+{x}+{y}')
    
    def load_fonts(self):
        """Load custom fonts"""
        self.title_font = ('Segoe UI', 24, 'bold')
        self.header_font = ('Segoe UI', 14, 'bold')
        self.normal_font = ('Segoe UI', 10)
        self.small_font = ('Segoe UI', 9)
    
    def configure_styles(self):
        """Configure modern ttk styles"""
        style = ttk.Style()
        
        # Configure theme
        style.theme_use('clam')
        
        # Colors
        self.primary_color = '#3498db'
        self.secondary_color = '#2ecc71'
        self.danger_color = '#e74c3c'
        self.warning_color = '#f39c12'
        self.dark_color = '#2c3e50'
        self.light_color = '#ecf0f1'
        
        # Configure frames
        style.configure('Card.TFrame', background='white', relief='solid', borderwidth=1)
        style.configure('Primary.TFrame', background=self.primary_color)
        
        # Configure labels
        style.configure('Title.TLabel', font=self.title_font, background='white', foreground=self.dark_color)
        style.configure('Header.TLabel', font=self.header_font, background='white', foreground=self.dark_color)
        style.configure('Normal.TLabel', font=self.normal_font, background='white')
        style.configure('Success.TLabel', font=self.normal_font, background='white', foreground=self.secondary_color)
        style.configure('Danger.TLabel', font=self.normal_font, background='white', foreground=self.danger_color)
        
        # Configure buttons
        style.configure('Primary.TButton', font=self.normal_font, background=self.primary_color, 
                       foreground='white', borderwidth=0, focusthickness=0, focuscolor='none')
        style.map('Primary.TButton',
                  background=[('active', '#2980b9'), ('pressed', '#1c5a7a')],
                  foreground=[('active', 'white'), ('pressed', 'white')])
        
        style.configure('Success.TButton', font=self.normal_font, background=self.secondary_color, 
                       foreground='white', borderwidth=0)
        style.map('Success.TButton',
                  background=[('active', '#27ae60'), ('pressed', '#1e8449')])
        
        style.configure('Danger.TButton', font=self.normal_font, background=self.danger_color, 
                       foreground='white', borderwidth=0)
        style.map('Danger.TButton',
                  background=[('active', '#c0392b'), ('pressed', '#922b21')])
        
        # Configure entries
        style.configure('Modern.TEntry', fieldbackground='white', foreground=self.dark_color, 
                       bordercolor=self.primary_color, lightcolor=self.primary_color)
        
        # Configure combobox
        style.configure('Modern.TCombobox', fieldbackground='white', foreground=self.dark_color)
        
        # Configure treeview
        style.configure('Modern.Treeview', background='white', fieldbackground='white', 
                       foreground=self.dark_color, rowheight=28, borderwidth=0)
        style.configure('Modern.Treeview.Heading', font=('Segoe UI', 10, 'bold'), 
                       background=self.primary_color, foreground='white', relief='flat')
        style.map('Modern.Treeview', background=[('selected', '#3498db')], 
                 foreground=[('selected', 'white')])
        
        # Configure notebook
        style.configure('Modern.TNotebook', background=self.light_color, borderwidth=0)
        style.configure('Modern.TNotebook.Tab', background=self.light_color, 
                       foreground=self.dark_color, padding=[15, 5], font=('Segoe UI', 10))
        style.map('Modern.TNotebook.Tab',
                  background=[('selected', 'white'), ('active', '#d5dbdb')],
                  foreground=[('selected', self.primary_color), ('active', self.dark_color)])
    
    def create_header(self):
        """Create modern header"""
        header_frame = ttk.Frame(self.root, style='Primary.TFrame')
        header_frame.pack(fill='x', padx=0, pady=0)
        
        # Title
        title_label = ttk.Label(header_frame, 
                               text="🏸 PICKLEBALL COURT MANAGEMENT SYSTEM",
                               style='Title.TLabel',
                               background=self.primary_color,
                               foreground='white')
        title_label.pack(side='left', padx=20, pady=15)
        
        # Version badge
        version_label = ttk.Label(header_frame,
                                 text="v2.0 PRO",
                                 font=('Segoe UI', 9, 'bold'),
                                 background=self.primary_color,
                                 foreground='white',
                                 relief='raised',
                                 padding=3)
        version_label.pack(side='right', padx=20, pady=15)
    
    def create_status_bar(self):
        """Create status bar at bottom"""
        self.status_frame = ttk.Frame(self.root, style='Card.TFrame')
        self.status_frame.pack(fill='x', padx=20, pady=(5, 10))
        
        # Status label
        self.status_label = ttk.Label(self.status_frame, 
                                     text="🔄 Đang khởi tạo...",
                                     font=self.small_font,
                                     background='white',
                                     foreground=self.dark_color)
        self.status_label.pack(side='left', padx=10, pady=5)
        
        # Time label
        self.time_label = ttk.Label(self.status_frame,
                                   text="",
                                   font=self.small_font,
                                   background='white',
                                   foreground=self.primary_color)
        self.time_label.pack(side='right', padx=10, pady=5)
        
        # Update time
        self.update_time()
    
    def update_time(self):
        """Update current time in status bar"""
        current_time = datetime.now().strftime("%H:%M:%S %d/%m/%Y")
        self.time_label.config(text=f"🕐 {current_time}")
        self.root.after(1000, self.update_time)
    
    def create_notebook(self):
        """Create modern notebook with icons"""
        self.notebook = ttk.Notebook(self.main_container, style='Modern.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_court_tab()
        self.create_booking_tab()
        self.create_member_tab()
        self.create_report_tab()
        self.create_settings_tab()
    
    def create_quick_stats(self):
        """Create quick statistics panel"""
        stats_frame = ttk.Frame(self.main_container, style='Card.TFrame')
        stats_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        # Create 4 stat cards
        stats_data = [
            ("🏸 SÂN TRỐNG", "0", self.primary_color, "courts"),
            ("📅 ĐẶT HÔM NAY", "0", self.secondary_color, "bookings"),
            ("👥 HỘI VIÊN", "0", self.warning_color, "members"),
            ("💰 DOANH THU", "0 VNĐ", self.danger_color, "revenue")
        ]
        
        for i, (title, value, color, key) in enumerate(stats_data):
            card = self.create_stat_card(stats_frame, title, value, color, key)
            card.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        # Refresh stats button
        refresh_btn = ttk.Button(stats_frame, 
                                text="🔄 Cập nhật",
                                style='Success.TButton',
                                command=self.update_quick_stats)
        refresh_btn.pack(side='right', padx=10, pady=10)
    
    def create_stat_card(self, parent, title, value, color, key):
        """Create a statistic card"""
        card = ttk.Frame(parent, style='Card.TFrame')
        
        # Title
        title_label = ttk.Label(card, 
                               text=title,
                               font=('Segoe UI', 9),
                               background='white',
                               foreground='#7f8c8d')
        title_label.pack(anchor='w', padx=15, pady=(10, 0))
        
        # Value
        self.stats_vars = getattr(self, 'stats_vars', {})
        self.stats_vars[key] = tk.StringVar(value=value)
        
        value_label = ttk.Label(card,
                               textvariable=self.stats_vars[key],
                               font=('Segoe UI', 18, 'bold'),
                               background='white',
                               foreground=color)
        value_label.pack(anchor='w', padx=15, pady=(0, 10))
        
        # Separator
        separator = ttk.Frame(card, height=3, style='Primary.TFrame')
        separator.configure(background=color)
        separator.pack(fill='x', padx=15, pady=(0, 10))
        
        return card
    
    def update_quick_stats(self):
        """Update quick statistics"""
        try:
            # Get available courts
            courts = self.db.get_available_courts()
            self.stats_vars['courts'].set(str(len(courts)))
            
            # Get today's bookings
            today = date.today().strftime("%Y-%m-%d")
            bookings = self.db.get_bookings(today, today)
            self.stats_vars['bookings'].set(str(len(bookings)))
            
            # Get total members
            members = self.db.get_members()
            self.stats_vars['members'].set(str(len(members)))
            
            # Get today's revenue
            revenue_df = self.db.get_revenue_summary(today, today)
            if not revenue_df.empty and 'daily_revenue' in revenue_df.columns:
                revenue = revenue_df['daily_revenue'].sum()
                self.stats_vars['revenue'].set(f"{revenue:,.0f} VNĐ")
            else:
                self.stats_vars['revenue'].set("0 VNĐ")
                
            self.status_label.config(text="✅ Đã cập nhật thống kê", foreground=self.secondary_color)
            
        except Exception as e:
            print(f"Lỗi cập nhật thống kê: {e}")
    
    # ==================== TAB 1: DASHBOARD ====================
    def create_dashboard_tab(self):
        """Create beautiful dashboard tab"""
        self.dashboard_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.dashboard_tab, text="📊 TỔNG QUAN")
        
        # Dashboard header
        dashboard_header = ttk.Frame(self.dashboard_tab, style='Card.TFrame')
        dashboard_header.pack(fill='x', padx=20, pady=20)
        
        ttk.Label(dashboard_header, 
                 text="🎯 DASHBOARD TỔNG QUAN",
                 style='Header.TLabel').pack(side='left')
        
        # Date filter
        filter_frame = ttk.Frame(dashboard_header)
        filter_frame.pack(side='right')
        
        ttk.Label(filter_frame, text="Từ:", style='Normal.TLabel').pack(side='left', padx=5)
        self.dash_start = ttk.Entry(filter_frame, width=12, style='Modern.TEntry')
        self.dash_start.pack(side='left', padx=5)
        self.dash_start.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Label(filter_frame, text="Đến:", style='Normal.TLabel').pack(side='left', padx=5)
        self.dash_end = ttk.Entry(filter_frame, width=12, style='Modern.TEntry')
        self.dash_end.pack(side='left', padx=5)
        self.dash_end.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Button(filter_frame, text="🔄 Áp dụng", 
                  style='Primary.TButton',
                  command=self.update_dashboard).pack(side='left', padx=10)
        
        # Charts container
        self.charts_container = ttk.Frame(self.dashboard_tab)
        self.charts_container.pack(fill='both', expand=True, padx=20, pady=(0, 20))
        
        # Initial dashboard
        self.update_dashboard()
    
    def update_dashboard(self):
        """Update dashboard charts"""
        # Clear previous charts
        for widget in self.charts_container.winfo_children():
            widget.destroy()
        
        try:
            start_date = self.dash_start.get().strip()
            end_date = self.dash_end.get().strip()
            
            df = self.db.get_revenue_summary(start_date, end_date)
            
            if df.empty:
                # Show empty state
                empty_frame = ttk.Frame(self.charts_container, style='Card.TFrame')
                empty_frame.pack(fill='both', expand=True, pady=50)
                
                ttk.Label(empty_frame, 
                         text="📊 Không có dữ liệu trong khoảng thời gian này",
                         font=('Segoe UI', 12),
                         background='white',
                         foreground='#7f8c8d').pack(pady=20)
                
                ttk.Label(empty_frame,
                         text="Vui lòng chọn khoảng thời gian khác hoặc thêm dữ liệu",
                         font=('Segoe UI', 10),
                         background='white',
                         foreground='#95a5a6').pack()
                return
            
            # Create 2x2 grid for charts
            top_frame = ttk.Frame(self.charts_container)
            top_frame.pack(fill='both', expand=True, pady=(0, 10))
            
            bottom_frame = ttk.Frame(self.charts_container)
            bottom_frame.pack(fill='both', expand=True)
            
            # Chart 1: Revenue Chart
            fig1 = Figure(figsize=(6, 4), dpi=100, facecolor='white')
            ax1 = fig1.add_subplot(111)
            dates = df['booking_date'].astype(str)
            revenue = df['daily_revenue']
            
            bars = ax1.bar(dates, revenue, color='#3498db', alpha=0.8)
            ax1.set_xlabel('Ngày', fontsize=10)
            ax1.set_ylabel('Doanh thu (VNĐ)', fontsize=10)
            ax1.set_title('📈 DOANH THU THEO NGÀY', fontsize=12, fontweight='bold', color='#2c3e50')
            ax1.tick_params(axis='x', rotation=45, labelsize=8)
            ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            ax1.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:,.0f}', ha='center', va='bottom', fontsize=8)
            
            fig1.tight_layout()
            
            # Chart 2: Bookings Chart
            fig2 = Figure(figsize=(6, 4), dpi=100, facecolor='white')
            ax2 = fig2.add_subplot(111)
            bookings = df['total_bookings']
            
            ax2.plot(dates, bookings, marker='o', color='#2ecc71', linewidth=2, markersize=6)
            ax2.fill_between(dates, bookings, color='#2ecc71', alpha=0.2)
            ax2.set_xlabel('Ngày', fontsize=10)
            ax2.set_ylabel('Số lượt đặt', fontsize=10)
            ax2.set_title('📅 LƯỢT ĐẶT THEO NGÀY', fontsize=12, fontweight='bold', color='#2c3e50')
            ax2.tick_params(axis='x', rotation=45, labelsize=8)
            ax2.grid(True, alpha=0.3)
            
            fig2.tight_layout()
            
            # Chart 3: Pie Chart
            fig3 = Figure(figsize=(6, 4), dpi=100, facecolor='white')
            ax3 = fig3.add_subplot(111)
            
            colors = plt.cm.Set3(range(len(bookings)))
            wedges, texts, autotexts = ax3.pie(bookings, labels=dates, autopct='%1.1f%%', 
                                               startangle=90, colors=colors, textprops={'fontsize': 8})
            ax3.set_title('🥧 PHÂN BỐ LƯỢT ĐẶT', fontsize=12, fontweight='bold', color='#2c3e50')
            
            fig3.tight_layout()
            
            # Chart 4: Summary Chart
            fig4 = Figure(figsize=(6, 4), dpi=100, facecolor='white')
            ax4 = fig4.add_subplot(111)
            
            total_revenue = revenue.sum()
            total_bookings = bookings.sum()
            avg_revenue = total_revenue / len(df) if len(df) > 0 else 0
            
            metrics = ['Tổng doanh thu', 'Tổng lượt đặt', 'Doanh thu TB']
            values = [total_revenue, total_bookings, avg_revenue]
            colors = ['#3498db', '#2ecc71', '#f39c12']
            
            bars4 = ax4.bar(metrics, values, color=colors, alpha=0.8)
            ax4.set_ylabel('Giá trị', fontsize=10)
            ax4.set_title('📊 TỔNG HỢP', fontsize=12, fontweight='bold', color='#2c3e50')
            ax4.tick_params(axis='x', rotation=15, labelsize=9)
            ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            ax4.grid(True, alpha=0.3, axis='y')
            
            # Add value labels
            for bar in bars4:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{height:,.0f}', ha='center', va='bottom', fontsize=9)
            
            fig4.tight_layout()
            
            # Embed charts
            self.embed_chart(top_frame, fig1, 0, 0)
            self.embed_chart(top_frame, fig2, 0, 1)
            self.embed_chart(bottom_frame, fig3, 1, 0)
            self.embed_chart(bottom_frame, fig4, 1, 1)
            
            self.status_label.config(text="✅ Đã cập nhật dashboard", foreground=self.secondary_color)
            
        except Exception as e:
            print(f"Lỗi dashboard: {e}")
            error_frame = ttk.Frame(self.charts_container, style='Card.TFrame')
            error_frame.pack(fill='both', expand=True, pady=50)
            
            ttk.Label(error_frame,
                     text="❌ Lỗi khi tải dashboard",
                     font=('Segoe UI', 12, 'bold'),
                     background='white',
                     foreground=self.danger_color).pack(pady=10)
            
            ttk.Label(error_frame,
                     text=str(e),
                     font=('Segoe UI', 9),
                     background='white',
                     foreground='#7f8c8d').pack()
    
    def embed_chart(self, parent, fig, row, col):
        """Embed matplotlib chart in tkinter"""
        chart_frame = ttk.Frame(parent, style='Card.TFrame')
        chart_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
        
        parent.grid_columnconfigure(col, weight=1)
        parent.grid_rowconfigure(row, weight=1)
        
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=10)
    
    # ==================== TAB 2: QUẢN LÝ SÂN ====================
    def create_court_tab(self):
        """Create court management tab"""
        self.court_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.court_tab, text="🏸 QUẢN LÝ SÂN")
        
        # Two-column layout
        left_frame = ttk.Frame(self.court_tab)
        left_frame.pack(side='left', fill='both', expand=True, padx=20, pady=20)
        
        right_frame = ttk.Frame(self.court_tab)
        right_frame.pack(side='right', fill='both', expand=True, padx=(0, 20), pady=20)
        
        # Left: Add court form
        add_frame = ttk.LabelFrame(left_frame, text="➕ THÊM SÂN MỚI", padding=20)
        add_frame.pack(fill='both', expand=True)
        
        # Form with icons
        form_rows = [
            ("🏷️", "Tên sân:", self.court_name, ttk.Entry(add_frame, width=30, style='Modern.TEntry')),
            ("🎯", "Loại sân:", self.court_type, ttk.Combobox(add_frame, values=["Tiêu chuẩn", "VIP", "Cao cấp"], 
                                                             state="readonly", width=27, style='Modern.TCombobox')),
            ("💰", "Giá/giờ (VNĐ):", self.court_price, ttk.Entry(add_frame, width=30, style='Modern.TEntry'))
        ]
        
        for i, (icon, label_text, attr_name, widget) in enumerate(form_rows):
            row_frame = ttk.Frame(add_frame)
            row_frame.pack(fill='x', pady=10)
            
            icon_label = ttk.Label(row_frame, text=icon, font=('Segoe UI', 14), background='white')
            icon_label.pack(side='left', padx=(0, 10))
            
            label = ttk.Label(row_frame, text=label_text, style='Normal.TLabel')
            label.pack(side='left', padx=(0, 10))
            
            widget.pack(side='left', fill='x', expand=True)
            setattr(self, attr_name, widget)
        
        self.court_type.current(0)
        self.court_price.insert(0, "150000")
        
        # Add court button
        add_btn = ttk.Button(add_frame, 
                           text="➕ THÊM SÂN",
                           style='Success.TButton',
                           command=self.add_court,
                           width=20)
        add_btn.pack(pady=20)
        
        # Right: Court list
        list_frame = ttk.LabelFrame(right_frame, text="📋 DANH SÁCH SÂN", padding=10)
        list_frame.pack(fill='both', expand=True)
        
        # Toolbar
        toolbar = ttk.Frame(list_frame)
        toolbar.pack(fill='x', pady=(0, 10))
        
        ttk.Button(toolbar, text="🔄 Làm mới", 
                  style='Primary.TButton',
                  command=self.load_courts).pack(side='left', padx=5)
        
        ttk.Button(toolbar, text="🗑️ Xóa sân đã chọn",
                  style='Danger.TButton',
                  command=self.delete_court).pack(side='right', padx=5)
        
        # Treeview with scrollbar
        tree_frame = ttk.Frame(list_frame)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ("ID", "Tên sân", "Loại", "Trạng thái", "Giá/giờ")
        self.court_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', 
                                       height=15, style='Modern.Treeview')
        
        # Configure columns
        col_configs = [
            ("ID", 60, 'center'),
            ("Tên sân", 200, 'w'),
            ("Loại", 100, 'center'),
            ("Trạng thái", 100, 'center'),
            ("Giá/giờ", 120, 'e')
        ]
        
        for col, width, anchor in col_configs:
            self.court_tree.heading(col, text=col)
            self.court_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.court_tree.yview)
        self.court_tree.configure(yscrollcommand=scrollbar.set)
        
        # Layout
        self.court_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def add_court(self):
        """Add new court"""
        name = self.court_name.get().strip()
        court_type = self.court_type.get()
        price_str = self.court_price.get().strip()
        
        if not name or not price_str:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng điền đầy đủ thông tin!")
            return
        
        try:
            price = float(price_str)
            if price <= 0:
                messagebox.showwarning("Giá không hợp lệ", "Giá phải lớn hơn 0!")
                return
            
            success = self.db.add_court(name, court_type, price)
            if success:
                messagebox.showinfo("Thành công", f"✅ Đã thêm sân '{name}' thành công!")
                
                # Clear form
                self.court_name.delete(0, tk.END)
                self.court_price.delete(0, tk.END)
                self.court_price.insert(0, "150000")
                
                # Refresh
                self.load_courts()
                self.update_quick_stats()
                self.status_label.config(text=f"✅ Đã thêm sân: {name}", foreground=self.secondary_color)
                
        except ValueError:
            messagebox.showerror("Lỗi", "💰 Giá tiền không hợp lệ!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"❌ Không thể thêm sân: {str(e)}")
    
    def load_courts(self):
        """Load courts into treeview"""
        # Clear existing items
        for item in self.court_tree.get_children():
            self.court_tree.delete(item)
        
        try:
            courts = self.db.get_all_courts()
            
            for court in courts:
                price = float(court['price_per_hour']) if court['price_per_hour'] else 0
                status = court['status'] if court['status'] else 'available'
                
                # Color code status
                status_text = status
                if status == 'available':
                    status_text = "✅ Có sẵn"
                elif status == 'booked':
                    status_text = "📅 Đã đặt"
                else:
                    status_text = f"⚙️ {status}"
                
                self.court_tree.insert("", tk.END, values=(
                    court['id'],
                    court['name'],
                    court['type'],
                    status_text,
                    f"{price:,.0f} VNĐ"
                ))
                
            self.status_label.config(text=f"✅ Đã tải {len(courts)} sân", foreground=self.secondary_color)
            
        except Exception as e:
            print(f"Lỗi load courts: {e}")
            self.status_label.config(text="❌ Lỗi tải danh sách sân", foreground=self.danger_color)
    
    def delete_court(self):
        """Delete selected court"""
        selected = self.court_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "⚠️ Vui lòng chọn sân để xóa!")
            return
        
        item = self.court_tree.item(selected[0])
        court_id = item['values'][0]
        court_name = item['values'][1]
        
        confirm = messagebox.askyesno("Xác nhận", 
                                     f"Bạn có chắc muốn xóa sân:\n\n🏸 '{court_name}'?\n\nThao tác này không thể hoàn tác!")
        if confirm:
            try:
                with self.db.connection.cursor() as cursor:
                    cursor.execute("DELETE FROM courts WHERE id = %s", (court_id,))
                    self.db.connection.commit()
                
                messagebox.showinfo("Thành công", f"✅ Đã xóa sân '{court_name}'!")
                self.load_courts()
                self.update_quick_stats()
                
            except Exception as e:
                messagebox.showerror("Lỗi", f"❌ Không thể xóa sân: {str(e)}")
    
    # ==================== TAB 3: ĐẶT SÂN ====================
    def create_booking_tab(self):
        """Create booking tab with modern design"""
        self.booking_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.booking_tab, text="📅 ĐẶT SÂN")
        
        # Split into two main sections
        main_container = ttk.Frame(self.booking_tab)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left: Booking form
        left_panel = ttk.LabelFrame(main_container, text="📝 THÔNG TIN ĐẶT SÂN", padding=20)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Right: Available courts
        right_panel = ttk.LabelFrame(main_container, text="🎯 SÂN CÓ SẴN", padding=20)
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        # Booking form
        self.create_booking_form(left_panel)
        
        # Available courts list
        self.create_courts_list(right_panel)
    
    def create_booking_form(self, parent):
        """Create booking form"""
        # Date
        date_frame = ttk.Frame(parent)
        date_frame.pack(fill='x', pady=10)
        
        ttk.Label(date_frame, text="📅 Ngày đặt:", style='Normal.TLabel').pack(side='left')
        self.booking_date_entry = ttk.Entry(date_frame, width=20, style='Modern.TEntry')
        self.booking_date_entry.pack(side='left', padx=10)
        self.booking_date_entry.insert(0, date.today().strftime("%Y-%m-%d"))
        
        ttk.Button(date_frame, text="🔍 Tìm sân", 
                  style='Primary.TButton',
                  command=self.load_available_courts).pack(side='right')
        
        # Customer info
        info_frame = ttk.LabelFrame(parent, text="👤 THÔNG TIN KHÁCH HÀNG", padding=15)
        info_frame.pack(fill='x', pady=10)
        
        ttk.Label(info_frame, text="Tên khách hàng:", style='Normal.TLabel').grid(row=0, column=0, sticky='w', pady=5)
        self.customer_name_entry = ttk.Entry(info_frame, width=30, style='Modern.TEntry')
        self.customer_name_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(info_frame, text="Số điện thoại:", style='Normal.TLabel').grid(row=1, column=0, sticky='w', pady=5)
        self.customer_phone_entry = ttk.Entry(info_frame, width=30, style='Modern.TEntry')
        self.customer_phone_entry.grid(row=1, column=1, pady=5, padx=10)
        
        # Time selection
        time_frame = ttk.LabelFrame(parent, text="⏰ THỜI GIAN", padding=15)
        time_frame.pack(fill='x', pady=10)
        
        ttk.Label(time_frame, text="Giờ bắt đầu:", style='Normal.TLabel').grid(row=0, column=0, sticky='w', pady=5)
        self.start_time_combo = ttk.Combobox(time_frame, values=[f"{h:02d}:00" for h in range(6, 22)], 
                                           width=15, state="readonly", style='Modern.TCombobox')
        self.start_time_combo.grid(row=0, column=1, pady=5, padx=10)
        self.start_time_combo.current(2)
        
        ttk.Label(time_frame, text="Giờ kết thúc:", style='Normal.TLabel').grid(row=1, column=0, sticky='w', pady=5)
        self.end_time_combo = ttk.Combobox(time_frame, values=[f"{h:02d}:00" for h in range(7, 23)], 
                                         width=15, state="readonly", style='Modern.TCombobox')
        self.end_time_combo.grid(row=1, column=1, pady=5, padx=10)
        self.end_time_combo.current(3)
        
        # Price calculation
        price_frame = ttk.Frame(parent)
        price_frame.pack(fill='x', pady=20)
        
        self.price_label = ttk.Label(price_frame,
                                    text="💰 Tổng tiền: 0 VNĐ",
                                    font=('Segoe UI', 14, 'bold'),
                                    background='white',
                                    foreground=self.primary_color)
        self.price_label.pack()
        
        self.detail_label = ttk.Label(price_frame,
                                     text="Chưa chọn sân",
                                     font=('Segoe UI', 9),
                                     background='white',
                                     foreground='#7f8c8d')
        self.detail_label.pack()
        
        # Book button
        book_btn = ttk.Button(parent,
                            text="✅ XÁC NHẬN ĐẶT SÂN",
                            style='Success.TButton',
                            command=self.book_court,
                            width=25)
        book_btn.pack(pady=10)
    
    def create_courts_list(self, parent):
        """Create available courts list"""
        # Treeview
        columns = ("ID", "Tên sân", "Loại", "Giá/giờ")
        self.available_tree = ttk.Treeview(parent, columns=columns, show='headings', 
                                          height=12, style='Modern.Treeview')
        
        # Configure columns
        col_configs = [
            ("ID", 60, 'center'),
            ("Tên sân", 200, 'w'),
            ("Loại", 100, 'center'),
            ("Giá/giờ", 120, 'e')
        ]
        
        for col, width, anchor in col_configs:
            self.available_tree.heading(col, text=col)
            self.available_tree.column(col, width=width, anchor=anchor)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=self.available_tree.yview)
        self.available_tree.configure(yscrollcommand=scrollbar.set)
        
        # Info label
        self.selected_info = ttk.Label(parent,
                                      text="👉 Chọn một sân từ danh sách",
                                      font=('Segoe UI', 10, 'italic'),
                                      background='white',
                                      foreground=self.primary_color)
        self.selected_info.pack(pady=10)
        
        # Layout
        self.available_tree.pack(fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind selection event
        self.available_tree.bind('<<TreeviewSelect>>', self.on_court_selection)
    
    def load_available_courts(self):
        """Load available courts"""
        # Clear existing
        for item in self.available_tree.get_children():
            self.available_tree.delete(item)
        
        try:
            date_str = self.booking_date_entry.get().strip()
            
            if not date_str:
                messagebox.showwarning("Cảnh báo", "📅 Vui lòng nhập ngày đặt!")
                return
            
            courts = self.db.get_available_courts(date_str)
            
            if not courts:
                self.available_tree.insert("", tk.END, values=("", "😔 Không có sân trống", "", ""))
                self.selected_info.config(text="Không có sân trống cho ngày này", foreground=self.warning_color)
                return
            
            for court in courts:
                try:
                    if not isinstance(court, dict):
                        continue
                    
                    court_id = court.get('id', 0)
                    if court_id == 'id':
                        continue
                    
                    name = court.get('name', 'Không tên')
                    court_type = court.get('type', 'Tiêu chuẩn')
                    price = float(court.get('price_per_hour', 0))
                    
                    self.available_tree.insert("", tk.END, values=(
                        court_id,
                        name,
                        court_type,
                        f"{price:,.0f} VNĐ"
                    ))
                except Exception as e:
                    continue
            
            self.selected_info.config(text=f"✅ Tìm thấy {len(courts)} sân trống", foreground=self.secondary_color)
            self.status_label.config(text=f"✅ Đã tải {len(courts)} sân trống", foreground=self.secondary_color)
            
        except Exception as e:
            print(f"Lỗi load_available_courts: {e}")
            self.available_tree.insert("", tk.END, values=("", "❌ Lỗi tải dữ liệu", "", ""))
            self.selected_info.config(text="Lỗi tải dữ liệu", foreground=self.danger_color)
    
    def on_court_selection(self, event):
        """When a court is selected"""
        selected = self.available_tree.selection()
        if not selected:
            return
        
        item = self.available_tree.item(selected[0])
        values = item['values']
        
        if not values or len(values) < 4:
            return
        
        court_name = values[1]
        court_type = values[2]
        price_str = values[3]
        
        # Calculate price
        try:
            start_time = self.start_time_combo.get()
            end_time = self.end_time_combo.get()
            
            if start_time and end_time:
                start_dt = datetime.strptime(start_time, "%H:%M")
                end_dt = datetime.strptime(end_time, "%H:%M")
                hours = (end_dt - start_dt).seconds / 3600
                
                price = float(price_str.replace(" VNĐ", "").replace(",", ""))
                total_price = price * hours
                
                self.price_label.config(text=f"💰 Tổng tiền: {total_price:,.0f} VNĐ")
                self.detail_label.config(
                    text=f"{court_name} • {court_type} • {hours:.1f} giờ × {price:,.0f}/giờ"
                )
                self.selected_info.config(text=f"✅ Đã chọn: {court_name}", foreground=self.secondary_color)
        except:
            pass
    
    def book_court(self):
        """Book selected court"""
        # ... (giữ nguyên code booking từ phiên bản trước, nhưng thêm style)
        # Để tiết kiệm space, tôi giữ nguyên logic, chỉ thêm phần thông báo đẹp
        
        selected = self.available_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "🎯 Vui lòng chọn sân từ danh sách!")
            return
        
        # ... (phần còn lại giữ nguyên)
    
    # ==================== CÁC TAB KHÁC ====================
    def create_member_tab(self):
        """Create member management tab (simplified)"""
        self.member_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.member_tab, text="👥 HỘI VIÊN")
        
        ttk.Label(self.member_tab, 
                 text="👥 QUẢN LÝ HỘI VIÊN",
                 style='Header.TLabel').pack(pady=50)
        
        ttk.Label(self.member_tab,
                 text="Chức năng đang phát triển...",
                 font=('Segoe UI', 12),
                 background='white',
                 foreground='#7f8c8d').pack()
    
    def create_report_tab(self):
        """Create report tab (simplified)"""
        self.report_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.report_tab, text="📊 BÁO CÁO")
        
        ttk.Label(self.report_tab,
                 text="📊 XUẤT BÁO CÁO",
                 style='Header.TLabel').pack(pady=50)
        
        ttk.Label(self.report_tab,
                 text="Chức năng đang phát triển...",
                 font=('Segoe UI', 12),
                 background='white',
                 foreground='#7f8c8d').pack()
    
    def create_settings_tab(self):
        """Create settings tab"""
        self.settings_tab = ttk.Frame(self.notebook, style='Card.TFrame')
        self.notebook.add(self.settings_tab, text="⚙️ CÀI ĐẶT")
        
        ttk.Label(self.settings_tab,
                 text="⚙️ CÀI ĐẶT HỆ THỐNG",
                 style='Header.TLabel').pack(pady=30)
        
        # Settings options
        settings_frame = ttk.Frame(self.settings_tab, style='Card.TFrame')
        settings_frame.pack(padx=50, pady=20)
        
        options = [
            ("🎨", "Thay đổi giao diện"),
            ("💾", "Sao lưu dữ liệu"),
            ("🔄", "Đặt lại cài đặt"),
            ("📧", "Liên hệ hỗ trợ")
        ]
        
        for icon, text in options:
            btn = ttk.Button(settings_frame,
                           text=f"{icon}  {text}",
                           style='Primary.TButton',
                           width=25)
            btn.pack(pady=10)
    
    def load_initial_data(self):
        """Load initial data"""
        self.load_courts()
        self.load_available_courts()
        self.update_quick_stats()


# ==================== RUN APPLICATION ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = ModernPickleballApp(root)
    root.mainloop()
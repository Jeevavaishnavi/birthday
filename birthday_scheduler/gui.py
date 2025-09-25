import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from csv_manager import CSVBirthdayManager
from scheduler import BirthdayScheduler
import threading
from datetime import datetime
from config import EMAIL_CONFIG, BIRTHDAY_MESSAGE


class BirthdayGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Birthday Scheduler - Dynamic Time Setting")
        self.root.geometry("800x700")

        self.csv_manager = CSVBirthdayManager()
        self.scheduler = BirthdayScheduler()
        self.scheduler_thread = None

        self.setup_gui()
        self.load_users()

    def setup_gui(self):
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(1, weight=1)

        # System Configuration Info
        config_frame = ttk.LabelFrame(main_frame, text="System Configuration", padding="10")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        config_info = f"""
📧 From Email: {EMAIL_CONFIG['from_email']}
💌 Fixed Message: "{BIRTHDAY_MESSAGE}"
📁 Data Source: CSV File (birthdays.csv)
🎨 Email Format: Beautiful HTML Design
⏰ Set Time: Dynamic (Set below)
"""
        info_label = ttk.Label(config_frame, text=config_info, foreground="green", font=("Arial", 9))
        info_label.grid(row=0, column=0, sticky=tk.W)

        # Time Setting Section
        time_frame = ttk.LabelFrame(main_frame, text="Set Email Sending Time", padding="10")
        time_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        time_frame.columnconfigure(1, weight=1)

        ttk.Label(time_frame, text="Send Time (HH:MM):*").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.time_entry = ttk.Entry(time_frame, width=15, font=("Arial", 12))
        self.time_entry.grid(row=0, column=1, sticky=tk.W, pady=2)
        self.time_entry.insert(0, "09:00")  # Default time

        ttk.Label(time_frame, text="24-hour format (e.g., 14:30 for 2:30 PM)",
                  foreground="gray", font=("Arial", 8)).grid(row=0, column=2, sticky=tk.W, padx=5)

        # Current time display
        self.current_time_label = ttk.Label(time_frame, text="", foreground="blue")
        self.current_time_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=2)
        self.update_current_time()

        # Add user form
        form_frame = ttk.LabelFrame(main_frame, text="Add Birthday Contact", padding="10")
        form_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        form_frame.columnconfigure(1, weight=1)

        # Form fields - Only name, email, phone, birth_date
        ttk.Label(form_frame, text="Full Name:*").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.name_entry = ttk.Entry(form_frame, width=30)
        self.name_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2)

        ttk.Label(form_frame, text="Email Address:*").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.email_entry = ttk.Entry(form_frame, width=30)
        self.email_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)

        ttk.Label(form_frame, text="Phone Number:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.phone_entry = ttk.Entry(form_frame, width=30)
        self.phone_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)

        ttk.Label(form_frame, text="Birth Date (YYYY-MM-DD):*").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.date_entry = ttk.Entry(form_frame, width=30)
        self.date_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=2)
        ttk.Label(form_frame, text="Example: 2003-09-25", foreground="gray", font=("Arial", 8)).grid(row=3, column=2,
                                                                                                     sticky=tk.W)

        # Form buttons
        button_frame_form = ttk.Frame(form_frame)
        button_frame_form.grid(row=4, column=1, sticky=tk.E, pady=10)

        ttk.Button(button_frame_form, text="➕ Add Contact", command=self.add_user).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame_form, text="🗑️ Clear Form", command=self.clear_form).pack(side=tk.LEFT, padx=5)

        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(button_frame, text="🚀 Start Scheduler", command=self.start_scheduler).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="⏹️ Stop Scheduler", command=self.stop_scheduler).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🔄 Refresh List", command=self.load_users).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="🗑️ Delete Selected", command=self.delete_user).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="📁 Import CSV", command=self.import_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=5)

        # Status label
        self.status_label = ttk.Label(main_frame, text="Status: Ready - Set time and click Start Scheduler",
                                      foreground="blue")
        self.status_label.grid(row=4, column=0, columnspan=2, pady=5)

        # Users list
        list_frame = ttk.LabelFrame(main_frame, text="Birthday Contacts (CSV Storage)", padding="10")
        list_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Treeview with scrollbar
        tree_frame = ttk.Frame(list_frame)
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Email", "Phone", "Birth Date"), show="headings")

        # Configure headings
        self.tree.heading("ID", text="ID")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Email", text="Email")
        self.tree.heading("Phone", text="Phone")
        self.tree.heading("Birth Date", text="Birth Date")

        # Configure columns
        self.tree.column("ID", width=40)
        self.tree.column("Name", width=120)
        self.tree.column("Email", width=150)
        self.tree.column("Phone", width=100)
        self.tree.column("Birth Date", width=100)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        main_frame.rowconfigure(5, weight=1)

    def update_current_time(self):
        """Update current time display"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.current_time_label.config(text=f"🕒 Current Time: {current_time}")
        self.root.after(1000, self.update_current_time)  # Update every second

    def add_user(self):
        name = self.name_entry.get()
        email = self.email_entry.get()
        phone = self.phone_entry.get()
        birth_date = self.date_entry.get()

        if not all([name, email, birth_date]):
            messagebox.showerror("Error", "Please fill all required fields (Name, Email, Birth Date)")
            return

        # Validate date format
        try:
            datetime.strptime(birth_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
            return

        try:
            success = self.csv_manager.add_user(name, email, phone, birth_date)
            if success:
                self.load_users()
                self.clear_form()
                messagebox.showinfo("Success",
                                    f"✅ Birthday contact added for {name}\n📧 Email: {email}\n📞 Phone: {phone if phone else 'Not provided'}")
            else:
                messagebox.showerror("Error", "Failed to add contact to CSV file")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add contact: {str(e)}")

    def clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)

    def load_users(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        users = self.csv_manager.get_all_users()
        for user in users:
            self.tree.insert("", tk.END, values=user[:5])  # ID, Name, Email, Phone, Birth Date

    def delete_user(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a contact to delete")
            return

        user_id = self.tree.item(selected_item[0])['values'][0]
        user_name = self.tree.item(selected_item[0])['values'][1]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {user_name}?"):
            success = self.csv_manager.delete_user(user_id)
            if success:
                self.load_users()
                messagebox.showinfo("Success", f"Contact {user_name} deleted successfully")
            else:
                messagebox.showerror("Error", "Failed to delete contact from CSV file")

    def import_csv(self):
        file_path = filedialog.askopenfilename(
            title="Select CSV file to import",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if file_path:
            try:
                # Show progress dialog
                progress = ttk.Progressbar(self.root, mode='indeterminate')
                progress.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
                progress.start()

                self.root.update()  # Update GUI to show progress bar

                imported_count = self.csv_manager.import_from_csv(file_path)
                progress.stop()
                progress.grid_remove()

                if imported_count > 0:
                    self.load_users()
                    messagebox.showinfo("Success", f"✅ Imported {imported_count} contacts from CSV file")
                else:
                    messagebox.showwarning("Warning",
                                           "No contacts were imported. Please check:\n\n1. CSV file format\n2. Column names (should contain 'name', 'email', 'birth_date')\n3. Data validity")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import CSV: {str(e)}")

    def export_csv(self):
        """Export current data to CSV file"""
        file_path = filedialog.asksaveasfilename(
            title="Save CSV file as",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if file_path:
            try:
                success = self.csv_manager.export_to_csv(file_path)
                if success:
                    messagebox.showinfo("Success", f"✅ Data exported to {file_path}")
                else:
                    messagebox.showerror("Error", "Failed to export data")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export CSV: {str(e)}")

    def start_scheduler(self):
        # Get the time from the time entry field
        send_time = self.time_entry.get().strip()

        if not send_time:
            messagebox.showerror("Error", "Please enter a send time (HH:MM)")
            return

        # Validate time format
        try:
            datetime.strptime(send_time, "%H:%M")
        except ValueError:
            messagebox.showerror("Error", "Invalid time format. Use HH:MM (24-hour format)")
            return

        if self.scheduler_thread and self.scheduler.running:
            messagebox.showinfo("Info", "Scheduler is already running")
            return

        # Start scheduler with the specified time
        self.scheduler_thread = threading.Thread(target=self.scheduler.start_scheduler, args=(send_time,))
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()

        self.status_label.config(text=f"Status: 🟢 Scheduler Running - Sending emails at {send_time}",
                                 foreground="green")
        messagebox.showinfo("Success",
                            "✅ Birthday Scheduler Started!\n\n"
                            f"📧 From: {EMAIL_CONFIG['from_email']}\n"
                            f"⏰ Set Send Time: {send_time}\n"
                            f"💌 Fixed Message: {BIRTHDAY_MESSAGE}\n"
                            "🎨 Beautiful HTML Emails\n"
                            "✅ Automated birthday wishes")

    def stop_scheduler(self):
        if self.scheduler.running:
            self.scheduler.stop_scheduler()
            self.status_label.config(text="Status: 🔴 Scheduler Stopped", foreground="red")
            messagebox.showinfo("Info", "Scheduler stopped")
        else:
            messagebox.showinfo("Info", "Scheduler is not running")

    def on_closing(self):
        if self.scheduler.running:
            self.scheduler.stop_scheduler()
        self.root.destroy()
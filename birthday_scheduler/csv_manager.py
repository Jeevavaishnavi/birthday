import csv
import os
from datetime import datetime
from tkinter import messagebox


class CSVBirthdayManager:
    def __init__(self, csv_file="birthdays.csv"):
        self.csv_file = csv_file
        self.init_csv()

    def init_csv(self):
        """Initialize CSV file with headers if not exists"""
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['id', 'name', 'email', 'phone', 'birth_date'])
            print("✅ CSV file initialized successfully")

    def add_user(self, name, email, phone, birth_date):
        """Add a new user to the CSV file"""
        try:
            # Read existing data to get next ID
            users = self.get_all_users()
            next_id = len(users) + 1

            with open(self.csv_file, 'a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow([next_id, name, email, phone, birth_date])
            return True
        except Exception as e:
            print(f"CSV Write Error: {e}")
            return False

    def get_all_users(self):
        """Get all users from the CSV file"""
        users = []
        try:
            with open(self.csv_file, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Skip rows with missing essential data
                    if not row.get('name') or not row.get('email') or not row.get('birth_date'):
                        continue
                    users.append((
                        int(row['id']),
                        row['name'],
                        row['email'],
                        row['phone'],
                        row['birth_date']
                    ))
        except FileNotFoundError:
            print("CSV file not found, initializing...")
            self.init_csv()
        except Exception as e:
            print(f"CSV Read Error: {e}")

        return users

    def get_today_birthdays(self):
        """Get birthdays for today"""
        today_birthdays = []
        try:
            today = datetime.now().strftime("%m-%d")
            users = self.get_all_users()

            for user in users:
                user_id, name, email, phone, birth_date = user
                # Extract month and day from birth_date (YYYY-MM-DD)
                if len(birth_date) >= 10:
                    bday_month_day = birth_date[5:10]  # Get MM-DD part

                    if bday_month_day == today:
                        today_birthdays.append(user)

            return today_birthdays
        except Exception as e:
            print(f"CSV Today Birthdays Error: {e}")
            return []

    def delete_user(self, user_id):
        """Delete a user by ID"""
        try:
            users = self.get_all_users()
            # Filter out the user to delete
            updated_users = [user for user in users if user[0] != user_id]

            # Rewrite the CSV file
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['id', 'name', 'email', 'phone', 'birth_date'])
                for user in updated_users:
                    writer.writerow(user)

            return True
        except Exception as e:
            print(f"CSV Delete Error: {e}")
            return False

    def import_from_csv(self, import_file_path):
        """Import data from another CSV file with flexible column mapping"""
        try:
            imported_count = 0
            with open(import_file_path, 'r', newline='', encoding='utf-8') as file:
                # Try to detect the delimiter
                sample = file.read(1024)
                file.seek(0)

                # Detect delimiter
                if ',' in sample:
                    delimiter = ','
                elif ';' in sample:
                    delimiter = ';'
                elif '\t' in sample:
                    delimiter = '\t'
                else:
                    delimiter = ','  # default to comma

                # First, read without DictReader to see the actual structure
                file.seek(0)
                sample_lines = []
                for i, line in enumerate(file):
                    if i < 5:  # Read first 5 lines to analyze structure
                        sample_lines.append(line.strip())
                    else:
                        break

                print(f"📄 Sample lines from CSV:")
                for i, line in enumerate(sample_lines):
                    print(f"Line {i}: {line}")

                file.seek(0)

                # Use reader first to get raw data
                reader = csv.reader(file, delimiter=delimiter)
                rows = list(reader)

                if not rows:
                    messagebox.showerror("Error", "CSV file is empty")
                    return 0

                # Find the header row (look for row containing expected column names)
                header_row_index = 0
                for i, row in enumerate(rows):
                    row_lower = [cell.strip().lower() for cell in row if cell.strip()]
                    if any('name' in cell for cell in row_lower) and any('email' in cell for cell in row_lower):
                        header_row_index = i
                        break

                print(f"🔍 Header found at row {header_row_index}")

                # Get header row and clean it
                header_row = [cell.strip() for cell in rows[header_row_index] if cell.strip()]
                print(f"📋 Cleaned header: {header_row}")

                # Map column names (case-insensitive)
                column_mapping = {}
                expected_columns = ['name', 'email', 'phone', 'birth_date', 'date of birth']

                for expected_col in expected_columns:
                    for actual_col in header_row:
                        if expected_col.lower() in actual_col.lower():
                            column_mapping[expected_col] = actual_col
                            break

                print(f"🔍 Column mapping: {column_mapping}")

                # Check if we have required columns
                required_found = False
                if column_mapping.get('name') and column_mapping.get('email') and (
                        column_mapping.get('birth_date') or column_mapping.get('date of birth')):
                    required_found = True

                if not required_found:
                    messagebox.showerror("Error",
                                         "CSV file must contain at least:\n"
                                         "- Name column\n"
                                         "- Email column\n"
                                         "- Birth date/Date of Birth column\n\n"
                                         f"Found columns: {header_row}")
                    return 0

                # Process data rows (skip header row)
                for row_num, row in enumerate(rows[header_row_index + 1:], header_row_index + 2):
                    try:
                        # Skip empty rows
                        if not any(cell.strip() for cell in row):
                            continue

                        # Create a dictionary from the row using header mapping
                        row_dict = {}
                        for i, header in enumerate(header_row):
                            if i < len(row):
                                row_dict[header] = row[i].strip()
                            else:
                                row_dict[header] = ""

                        # Extract data using column mapping
                        name = row_dict.get(column_mapping.get('name', ''), '').strip()
                        email = row_dict.get(column_mapping.get('email', ''), '').strip()
                        phone = row_dict.get(column_mapping.get('phone', ''), '').strip()

                        # Try both birth_date and date of birth
                        birth_date = (row_dict.get(column_mapping.get('birth_date', ''), '').strip() or
                                      row_dict.get(column_mapping.get('date of birth', ''), '').strip())

                        # Skip empty rows
                        if not name or not email or not birth_date:
                            print(f"⚠️ Skipping row {row_num}: Missing required data")
                            continue

                        # Validate and convert date format
                        original_date = birth_date
                        birth_date = self.normalize_date(birth_date)

                        if not birth_date:
                            print(f"⚠️ Skipping row {row_num}: Invalid date format '{original_date}'")
                            continue

                        success = self.add_user(name, email, phone, birth_date)
                        if success:
                            imported_count += 1
                            print(f"✅ Imported: {name} - {email} - {birth_date}")
                        else:
                            print(f"❌ Failed to import: {name}")

                    except Exception as row_error:
                        print(f"❌ Error importing row {row_num}: {row_error}")
                        continue

            return imported_count

        except Exception as e:
            print(f"CSV Import Error: {e}")
            messagebox.showerror("CSV Import Error", f"Failed to import CSV: {str(e)}")
            return 0

    def normalize_date(self, date_str):
        """Convert various date formats to YYYY-MM-DD"""
        if not date_str:
            return None

        date_str = date_str.strip()

        # Try different date formats
        date_formats = [
            "%Y-%m-%d",  # 2023-12-31
            "%d/%m/%Y",  # 31/12/2023
            "%m/%d/%Y",  # 12/31/2023
            "%d-%m-%Y",  # 31-12-2023
            "%m-%d-%Y",  # 12-31-2023
            "%Y/%m/%d",  # 2023/12/31
        ]

        for fmt in date_formats:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                return date_obj.strftime("%Y-%m-%d")
            except ValueError:
                continue

        return None

    def export_to_csv(self, export_file_path):
        """Export current data to a CSV file"""
        try:
            users = self.get_all_users()
            with open(export_file_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['id', 'name', 'email', 'phone', 'birth_date'])
                for user in users:
                    writer.writerow(user)
            return True
        except Exception as e:
            print(f"CSV Export Error: {e}")
            return False

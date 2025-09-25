import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import time
import threading
from csv_manager import CSVBirthdayManager
from config import EMAIL_CONFIG, SCHEDULER_CONFIG, BIRTHDAY_MESSAGE
from email_templates import get_birthday_html_template, get_birthday_text_template

class BirthdayScheduler:
    def __init__(self):
        self.csv_manager = CSVBirthdayManager()
        self.running = False
        self.thread = None
        # Configuration from config file
        self.from_email = EMAIL_CONFIG['from_email']
        self.password = EMAIL_CONFIG['password']
        self.smtp_server = EMAIL_CONFIG['smtp_server']
        self.smtp_port = EMAIL_CONFIG['smtp_port']
        self.check_interval = SCHEDULER_CONFIG['check_interval']
        self.fixed_send_time = None  # Will be set at runtime

    def set_send_time(self, send_time):
        """Set the send time dynamically"""
        self.fixed_send_time = send_time
        print(f"⏰ Send time set to: {self.fixed_send_time}")

    def send_email(self, to_email, name, birth_date, phone=""):
        """Send HTML birthday email with fixed message"""
        try:
            # Create message container
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🎉 Happy Birthday {name}! 🎂"
            msg['From'] = self.from_email
            msg['To'] = to_email

            # Create HTML and plain text versions
            html_content = get_birthday_html_template(name, birth_date, phone)
            text_content = get_birthday_text_template(name, birth_date, phone)

            # Attach both versions
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')

            msg.attach(part1)
            msg.attach(part2)

            print(f"🔐 Connecting to SMTP server: {self.smtp_server}:{self.smtp_port}")
            print(f"📧 Preparing email for: {name} <{to_email}>")

            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.from_email, self.password)
            server.send_message(msg)
            server.quit()

            print(f"✅ Beautiful HTML birthday email sent to {name} at {to_email}")
            return True
        except Exception as e:
            print(f"❌ Error sending to {to_email}: {str(e)}")
            return False

    def check_and_send_birthdays(self):
        """Check for birthdays and send emails at the set time"""
        if not self.fixed_send_time:
            print("⚠️ No send time set yet")
            return

        today_birthdays = self.csv_manager.get_today_birthdays()
        current_time = datetime.now().strftime("%H:%M")
        current_date = datetime.now().strftime("%Y-%m-%d")

        print(f"⏰ Checking birthdays... Current time: {current_time}, Set send time: {self.fixed_send_time}")
        print(f"🎂 Found {len(today_birthdays)} birthdays today")

        emails_sent = 0

        # Only send emails if current time matches the set send time
        if current_time == self.fixed_send_time:
            for user in today_birthdays:
                user_id, name, email, phone, birth_date = user

                print(f"👤 Sending to: {name} | Email: {email} | Phone: {phone} | Birth Date: {birth_date}")

                # Send beautiful HTML email
                success = self.send_email(email, name, birth_date, phone)
                if success:
                    emails_sent += 1

            if emails_sent > 0:
                print(f"📬 Successfully sent {emails_sent} beautiful birthday emails at {self.fixed_send_time}")
            else:
                print("💤 No birthdays to send emails for today")
        else:
            print(f"⏳ Not yet time to send emails. Waiting for {self.fixed_send_time} (Current: {current_time})")

    def start_scheduler(self, send_time):
        """Start the background scheduler with dynamic time"""
        self.set_send_time(send_time)
        self.running = True
        print("🎉 Birthday Scheduler Started!")
        print(f"📧 From Email: {self.from_email}")
        print(f"🔐 SMTP Server: {self.smtp_server}:{self.smtp_port}")
        print(f"⏰ Set Send Time: {self.fixed_send_time}")
        print(f"💌 Fixed Message: {BIRTHDAY_MESSAGE}")
        print(f"📁 Data Source: CSV File")
        print(f"🔔 Checking every {self.check_interval} seconds...")
        print("-" * 60)

        while self.running:
            try:
                self.check_and_send_birthdays()
                time.sleep(self.check_interval)
            except Exception as e:
                print(f"⚠️ Scheduler error: {e}")
                time.sleep(self.check_interval)

    def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        print("⏹️ Birthday Scheduler Stopped")
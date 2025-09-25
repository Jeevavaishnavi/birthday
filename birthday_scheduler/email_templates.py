from config import BIRTHDAY_MESSAGE
from datetime import datetime


def get_birthday_html_template(name, birth_date, phone=""):
    """Generate beautiful HTML birthday email template with fixed message"""

    # Calculate age if birth date is provided
    try:
        birth_year = int(birth_date.split('-')[0])
        current_year = datetime.now().year
        age = current_year - birth_year
        age_text = f"turning {age} years young!"
    except:
        age_text = "your special day!"

    phone_section = f"""
    <p style="color: #666; font-size: 14px;">
        <strong>Phone:</strong> {phone if phone else 'Not provided'}
    </p>
    """ if phone else ""

    html_template = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{
            font-family: 'Arial', sans-serif;
            background-color: #f4f4f4;
            margin: 0;
            padding: 0;
        }}
        .container {{
            max-width: 600px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .content {{
            padding: 30px;
            color: #333;
        }}
        .birthday-cake {{
            font-size: 48px;
            text-align: center;
            margin: 20px 0;
        }}
        .message {{
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            border-left: 4px solid #667eea;
        }}
        .footer {{
            background-color: #f1f3f4;
            padding: 20px;
            text-align: center;
            color: #666;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎉 Happy Birthday, {name}! 🎂</h1>
            <p>Wishing you a fantastic day {age_text}</p>
        </div>

        <div class="content">
            <div class="birthday-cake">
                🎂✨🎁🥳
            </div>

            <div class="message">
                <h2>Dear {name},</h2>
                <p><strong>{BIRTHDAY_MESSAGE}</strong></p>
                <p>On this special day, we want to send you our warmest wishes and biggest smiles! May your birthday be filled with joy, laughter, and wonderful moments with your loved ones.</p>

                <p>May this new year of your life bring you:</p>
                <ul>
                    <li>🌟 Success in all your endeavors</li>
                    <li>💖 Happiness and good health</li>
                    <li>🎯 Achievement of your dreams</li>
                    <li>👨‍👩‍👧‍👦 Wonderful times with family and friends</li>
                </ul>
            </div>

            {phone_section}

            <p style="text-align: center; margin-top: 30px;">
                <strong>With warmest regards,</strong><br>
                <span style="color: #667eea;">Birthday Wishes Team</span>
            </p>
        </div>

        <div class="footer">
            <p>This email was sent automatically by Birthday Scheduler System</p>
            <p>© 2024 Birthday Scheduler. All wishes delivered with 💝</p>
        </div>
    </div>
</body>
</html>
    """
    return html_template


def get_birthday_text_template(name, birth_date, phone=""):
    """Generate plain text version for email clients that don't support HTML"""
    try:
        birth_year = int(birth_date.split('-')[0])
        current_year = datetime.now().year
        age = current_year - birth_year
        age_text = f"turning {age} years young!"
    except:
        age_text = "your special day!"

    phone_text = f"\nPhone: {phone}" if phone else ""

    text_template = f"""
HAPPY BIRTHDAY, {name.upper()}! 🎉

Wishing you a fantastic day {age_text}

Dear {name},

{BIRTHDAY_MESSAGE},{name}

On this special day, we want to send you our warmest wishes and biggest smiles! 
May your birthday be filled with joy, laughter, and wonderful moments with your loved ones.

May this new year of your life bring you:
- Success in all your endeavors
- Happiness and good health  
- Achievement of your dreams
- Wonderful times with family and friends{phone_text}

With warmest regards,
Birthday Wishes Team

---
This email was sent automatically by Birthday Scheduler System
© 2024 Birthday Scheduler. All wishes delivered with love 💝
    """
    return text_template
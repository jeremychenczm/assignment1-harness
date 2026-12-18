from datetime import datetime
from cs329z_hw1.types import Email


def format_email(email: Email):
    date = email["date"]
    try:
        date = datetime.fromisoformat(date.replace("Z", "+00:00")).strftime("%A %Y-%m-%d %H:%M UTC")
    except ValueError:
        pass
    return (
        f"From: {email['from']}\n"
        f"To: {', '.join(email['to'])}\n"
        f"Date: {date}\n"
        f"Subject: {email['subject']}\n\n"
        f"{email['body']}"
    )

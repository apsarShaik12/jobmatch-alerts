import smtplib
from email.mime.text import MIMEText
from config import EMAIL_CONFIG

def send_email(to_email, subject, body):
    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = EMAIL_CONFIG["sender_email"]
    msg["To"] = to_email

    print("🔐 Trying to login with:", EMAIL_CONFIG["sender_email"])

    # Connect with TLS (Port 587)
    with smtplib.SMTP(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"]) as server:
        server.starttls()  # upgrade to secure connection
        server.login(EMAIL_CONFIG["sender_email"], EMAIL_CONFIG["app_password"])
        server.send_message(msg)
        print(f"✅ Email sent to {to_email}")









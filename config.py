DB_CONFIG = {
    "host": "localhost",
    "user": "root",          # replace with your MySQL username
    "password": "apsar000",  # replace with your MySQL password
    "database": "job_match"
}

EMAIL_CONFIG = {
    "sender_email": "forstocks000@gmail.com",   # your Gmail
    "app_password": "jbug srae zofg lqef",       # your Google App Password
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587                         # TLS port
}


# 🔑 Minimum required matching % between user skills & job skills
MATCH_THRESHOLD = 0.7  # 50% (can change to 0.6 for 60%, etc.)

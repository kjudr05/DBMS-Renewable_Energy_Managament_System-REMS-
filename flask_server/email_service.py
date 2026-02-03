import smtplib
from email.message import EmailMessage

EMAIL = "kjkavya91@gmail.com"
APP_PASSWORD = "sbvw oimd nnre tgis"  # Gmail App Password

def send_otp_email(receiver, otp):
    msg = EmailMessage()
    msg["Subject"] = "REMS Login OTP"
    msg["From"] = EMAIL
    msg["To"] = receiver
    msg.set_content(f"""
Your OTP for REMS login is: {otp}

Valid for 5 minutes.
Do not share this OTP.
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, APP_PASSWORD)
        server.send_message(msg)

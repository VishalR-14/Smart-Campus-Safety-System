import os
import smtplib
import time
from email.message import EmailMessage
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

# ==============================
# CONFIG
# ==============================
ALERT_COOLDOWN = 20  # seconds
last_alert_time = 0


# ==============================
# EMAIL ALERT
# ==============================
def send_email_alert(message, image_path=None):
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")

    if not sender or not password or not receiver:
        print("❌ Email not configured")
        return

    try:
        email = EmailMessage()
        email["From"] = sender
        email["To"] = receiver
        email["Subject"] = "⚠ SECURITY ALERT — Smart Campus Safety System"
        email.set_content(message)

        # 🔥 OPTIONAL: attach image
        if image_path and os.path.exists(image_path):
            with open(image_path, "rb") as f:
                img_data = f.read()
                email.add_attachment(
                    img_data,
                    maintype="image",
                    subtype="jpeg",
                    filename="alert.jpg"
                )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.send_message(email)

        print("✅ Email alert sent")

    except Exception as e:
        print("❌ Email failed:", e)


# ==============================
# SMS ALERT
# ==============================
def send_sms_alert(message):
    sid = os.getenv("TWILIO_SID")
    auth = os.getenv("TWILIO_AUTH")
    from_no = os.getenv("TWILIO_FROM")
    to_no = os.getenv("TWILIO_TO")

    if not sid or not auth or not from_no or not to_no:
        print("❌ SMS not configured")
        return

    try:
        client = Client(sid, auth)

        client.messages.create(
            body=message,
            from_=from_no,
            to=to_no
        )

        print("✅ SMS sent")

    except Exception as e:
        print("❌ SMS failed:", e)


# ==============================
# MAIN ALERT FUNCTION
# ==============================
def trigger_alert(message, image_path=None):
    global last_alert_time

    current_time = time.time()

    # ==============================
    # COOLDOWN CHECK
    # ==============================
    if current_time - last_alert_time < ALERT_COOLDOWN:
        print("⏳ Alert skipped (cooldown active)")
        return

    print("🚨 ALERT TRIGGERED")

    try:
        # Send alerts
        send_email_alert(message, image_path)
        send_sms_alert(message)

        last_alert_time = current_time

    except Exception as e:
        print("❌ Alert system error:", e)
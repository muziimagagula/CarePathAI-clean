import smtplib
import ssl
from email.message import EmailMessage

# Update with your email + app password
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"

def send_email(recipient, subject, body, attachment_path=None):
    try:
        msg = EmailMessage()
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient
        msg["Subject"] = subject
        msg.set_content(body)

        # Attach PDF if provided
        if attachment_path:
            with open(attachment_path, "rb") as f:
                file_data = f.read()
                file_name = attachment_path.split("/")[-1]
            msg.add_attachment(file_data, maintype="application", subtype="pdf", filename=file_name)

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

import smtplib
import imaplib
import email
import re
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication

EMAIL_REGEX = r"[^@]+@[^@]+\.[^@]+"

class EmailService:
    @staticmethod
    def send_email(sender, password, recipient, subject, message, attachment_path=None):
        if not re.match(EMAIL_REGEX, sender):
            raise ValueError("Invalid sender email")
        
        msg = MIMEMultipart()
        msg['From'] = sender
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))
        
        if attachment_path:
            with open(attachment_path, 'rb') as f:
                part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
                msg.attach(part)
        
        if "gmail.com" in sender:
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        elif "outlook.com" in sender or "hotmail.com" in sender:
            server = smtplib.SMTP("smtp.office365.com", 587)
            server.starttls()
        else:
            raise Exception("Unsupported email provider")
        
        server.login(sender, password)
        server.send_message(msg)
        server.quit()

    @staticmethod
    def fetch_emails(email_user, email_pass, num_emails=10):
        if "gmail.com" in email_user:
            imap = imaplib.IMAP4_SSL("imap.gmail.com")
        else:
            imap = imaplib.IMAP4_SSL("outlook.office365.com")
            
        imap.login(email_user, email_pass)
        imap.select("inbox")
        
        _, messages = imap.search(None, "ALL")
        mail_ids = messages[0].split()[-num_emails:]
        
        emails = []
        for mail_id in reversed(mail_ids):
            _, data = imap.fetch(mail_id, "(RFC822)")
            for response_part in data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    body = ""
                    
                    # Extract email body (supports multipart emails)
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))
                            if content_type == "text/plain" and "attachment" not in content_disposition:
                                try:
                                    body = part.get_payload(decode=True).decode()
                                except:
                                    pass
                                break
                    else:
                        try:
                            body = msg.get_payload(decode=True).decode()
                        except:
                            pass
                    
                    emails.append({
                        "subject": msg["subject"] or "No Subject",
                        "from": msg["from"] or "Unknown Sender",
                        "body": body
                    })
        imap.logout()
        return emails
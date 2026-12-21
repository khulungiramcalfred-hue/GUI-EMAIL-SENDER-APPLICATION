Email Sender Application Documentation

Overview
This email client application is a Python-based GUI tool that allows users to send and receive emails with features like attachment handling, PDF preview, and inbox management. The application is built with Tkinter for the interface and uses SMTP/IMAP protocols for email communication.

Features
Email Sending:

Send plain text emails

Add file attachments

Support for Gmail and Outlook/Hotmail accounts

PDF preview before sending

Inbox Management:

View last 10 emails

See sender and subject information

Preview email content

One-click reply functionality

Security:

SSL/TLS encrypted connections

Password masking

Secure authentication

User Experience:

Tabbed interface (Send/Inbox)

Threaded operations (non-blocking UI)

Cross-platform compatibility

Installation
Prerequisites
Python 3.13+

Required packages:
pip install reportlab

Setup
Download the application files:

text
email_app
├── email_utils.py
├── pdf_utils.py
└── app.py


Run the application:

bash
python app.py

Usage Guide
1. Sending Emails
Switch to the "Send Email" tab

Enter your email credentials

Fill in recipient, subject, and message

Optional:

Click "Attach File" to add attachments

Click "Preview PDF" to see a preview

Click "Send" to dispatch the email

2. Managing Inbox
Switch to the "Inbox" tab

Click "Load Inbox" after entering credentials

View email list (sender and subject)

Click any email to:

View message content

Reply directly (pre-fills form)

3. Security Notes
The application doesn't store credentials

Use app-specific passwords for Gmail

Enable "Less secure apps" for non-Gmail accounts

Technical Architecture
Module Structure
text
email_utils.py        # Email handling core
├── EmailService      # Main email operations
pdf_utils.py          # PDF generation
├── create_email_pdf  # Creates PDF previews
app.py                # GUI application
├── EmailApp          # Main application class

Key Components
1. EmailService (email_utils.py)
send_email(): Handles email sending with attachments

fetch_emails(): Retrieves emails from IMAP server

extract_body(): Parses email content (supports multipart)

2. PDF Utilities (pdf_utils.py)
create_email_pdf(): Generates PDF previews with:

Recipient address

Subject line

Message body

3. GUI Application (app.py)
Tabbed Interface:

Send Email tab: Input fields + action buttons

Inbox tab: Treeview email list + controls

Threaded Operations:

send_email_threaded()

load_inbox_threaded()

UI Features:

Attachment management

Reply pre-filling

Error handling

Troubleshooting
Common Issues
Authentication Errors:

Enable "Less secure apps" in Gmail settings

Use app-specific passwords for 2FA accounts

Verify correct credentials

Connection Issues:

Check internet connection

Verify firewall allows outbound connections

Try different network

Attachment Problems:

Check file size limits (25MB for Gmail)

Ensure files aren't open in other programs

Try common file formats (.pdf, .docx, .xlsx)

Inbox Loading Failure:

Ensure IMAP is enabled in email settings

Check server addresses match provider

Verify correct credentials

Error Messages
"Invalid sender email": Ensure proper email format

"Unsupported provider": Currently supports Gmail/Outlook

"Please fill in all fields": Complete required fields

"Inbox Error": Usually credential or connection issue

Customization
Adding New Email Providers
Edit email_utils.py:

python
if "yourdomain.com" in sender:
    server = smtplib.SMTP_SSL("smtp.yourdomain.com", 465)
For IMAP:

python
if "yourdomain.com" in email_user:
    imap = imaplib.IMAP4_SSL("imap.yourdomain.com")
Modifying UI
Edit main_application.py to:

Change window size: self.root.geometry("800x700")

Add new fields: Modify fields list in _setup_send_tab()

Change colors: Add style = ttk.Style() configurations

Extending Features
Possible enhancements:

Add CC/BCC fields

Implement HTML email support

Add search functionality to inbox

Include folder management

Implement email deletion

Security Considerations
Never commit credentials to version control

Consider using environment variables for sensitive data

Use encrypted connections (SSL/TLS)

Regularly update dependencies

Consider OAuth2 authentication for production use

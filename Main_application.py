import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from email_utils import EmailService
from pdf_utils import create_email_pdf

class EmailApp:
    def __init__(self, root):
        self.root = root
        self.root.title(" Email Sender Application")
        self.root.geometry("800x650")
        self.attachment_path = None
        self.email_data = []  # Store email data for inbox
        self.setup_ui()
        
        # Set default values for testing (remove in production)
        self.set_test_values()

    def setup_ui(self):
        # Create notebook (tabbed interface)
        notebook = ttk.Notebook(self.root)
        
        # Create tabs
        send_tab = ttk.Frame(notebook, padding=10)
        inbox_tab = ttk.Frame(notebook, padding=10)
        
        notebook.add(send_tab, text="📧 Compose")
        notebook.add(inbox_tab, text="📥 Inbox")
        notebook.pack(expand=True, fill='both')
        
        # Setup tabs
        self.setup_send_tab(send_tab)
        self.setup_inbox_tab(inbox_tab)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(
            self.root, 
            textvariable=self.status_var, 
            relief=tk.SUNKEN, 
            anchor=tk.W,
            padding=(5, 2)
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_var.set("Ready")

    def setup_send_tab(self, tab):
        # Form frame
        form_frame = ttk.LabelFrame(tab, text="Compose Email", padding=10)
        form_frame.pack(fill='both', expand=True)
        
        # Form fields
        fields = [
            ("Your Email", "sender_email", {}),
            ("Password", "sender_password", {"show": "*"}),
            ("To", "recipient_email", {}),
            ("Subject", "subject", {})
        ]
        
        self.inputs = {}
        for label, name, options in fields:
            frame = ttk.Frame(form_frame)
            frame.pack(fill='x', pady=5)
            
            ttk.Label(frame, text=label, width=12).pack(side='left')
            entry = ttk.Entry(frame, **options)
            entry.pack(side='left', fill='x', expand=True, padx=5)
            self.inputs[name] = entry
        
        # Message body
        ttk.Label(form_frame, text="Message").pack(anchor='w', pady=(10, 0))
        self.body = tk.Text(form_frame, height=12, wrap='word')
        self.body.pack(fill='both', expand=True, pady=5)
        
        # Scrollbar for text area
        scrollbar = ttk.Scrollbar(form_frame, command=self.body.yview)
        scrollbar.pack(side='right', fill='y')
        self.body.config(yscrollcommand=scrollbar.set)
        
        # Attachment area
        attachment_frame = ttk.Frame(form_frame)
        attachment_frame.pack(fill='x', pady=5)
        
        self.attachment_label = ttk.Label(
            attachment_frame, 
            text="No file attached",
            foreground="gray"
        )
        self.attachment_label.pack(side='left', padx=5)
        
        # Button frame
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill='x', pady=10)
        
        ttk.Button(
            button_frame, 
            text="Attach File", 
            command=self.attach_file
        ).pack(side='left', padx=5)
        
        ttk.Button(
            button_frame, 
            text="Preview PDF", 
            command=self.preview_pdf
        ).pack(side='left', padx=5)
        
        ttk.Button(
            button_frame, 
            text="Clear All", 
            command=self.clear_form,
            style='TButton'
        ).pack(side='left', padx=5)
        
        ttk.Button(
            button_frame, 
            text="Send Email", 
            command=self.send_email_threaded,
            style='Accent.TButton'
        ).pack(side='right', padx=5)
        
        # Configure styles
        style = ttk.Style()
        style.configure('Accent.TButton', foreground='white', background='#0078D7')

    def setup_inbox_tab(self, tab):
        # Control frame
        control_frame = ttk.Frame(tab)
        control_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Button(
            control_frame, 
            text="↻ Refresh Inbox", 
            command=self.load_inbox_threaded
        ).pack(side='left', padx=5)
        
        ttk.Label(
            control_frame, 
            text="Last 10 emails"
        ).pack(side='right', padx=5)
        
        # Email list
        self.inbox_list = ttk.Treeview(
            tab, 
            columns=("from", "subject"), 
            show="headings",
            selectmode="browse"
        )
        
        # Configure columns
        self.inbox_list.heading("from", text="From", anchor='w')
        self.inbox_list.heading("subject", text="Subject", anchor='w')
        self.inbox_list.column("from", width=200, anchor='w')
        self.inbox_list.column("subject", width=400, anchor='w')
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(tab, orient="vertical", command=self.inbox_list.yview)
        self.inbox_list.configure(yscrollcommand=scrollbar.set)
        
        self.inbox_list.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Bind selection event
        self.inbox_list.bind("<<TreeviewSelect>>", self.show_message_detail)

    def set_test_values(self):
        # For testing/demonstration purposes only
        self.inputs["sender_email"].insert(0, "your_email@example.com")
        self.inputs["sender_password"].insert(0, "yourpassword")
        self.inputs["recipient_email"].insert(0, "recipient@example.com")
        self.inputs["subject"].insert(0, "Test Email")
        self.body.insert("1.0", "Hello,\n\nThis is a test email sent from the professional email client.\n\nBest regards,\nYour Name")

    def attach_file(self):
        filetypes = (
            ('All files', '*.*'),
            ('Text files', '*.txt'),
            ('PDF files', '*.pdf'),
            ('Image files', '*.jpg *.png')
        )
        
        filepath = filedialog.askopenfilename(filetypes=filetypes)
        if filepath:
            self.attachment_path = filepath
            filename = os.path.basename(filepath)
            self.attachment_label.config(text=f"📎 {filename}", foreground="black")
            self.status_var.set(f"Attached: {filename}")

    def preview_pdf(self):
        recipient = self.inputs["recipient_email"].get()
        subject = self.inputs["subject"].get()
        body_text = self.body.get("1.0", tk.END).strip()
        
        if not recipient or not subject or not body_text:
            messagebox.showerror("Error", "Recipient, subject, and message are required")
            return
        
        try:
            self.status_var.set("Generating PDF preview...")
            pdf_path = create_email_pdf(recipient, subject, body_text)
            
            if os.name == 'nt':
                os.startfile(pdf_path)
            elif os.name == 'posix':
                os.system(f'open "{pdf_path}"' if os.uname().sysname == 'Darwin' else f'xdg-open "{pdf_path}"')
            
            self.status_var.set(f"PDF preview created: {pdf_path}")
        except Exception as e:
            messagebox.showerror("PDF Error", f"Failed to create PDF: {str(e)}")
            self.status_var.set("PDF creation failed")

    def clear_form(self):
        for entry in self.inputs.values():
            entry.delete(0, tk.END)
        self.body.delete("1.0", tk.END)
        self.attachment_path = None
        self.attachment_label.config(text="No file attached", foreground="gray")
        self.status_var.set("Form cleared")

    def send_email_threaded(self):
        threading.Thread(target=self.send_email, daemon=True).start()

    def send_email(self):
        try:
            # Get form values
            sender = self.inputs["sender_email"].get()
            password = self.inputs["sender_password"].get()
            recipient = self.inputs["recipient_email"].get()
            subject = self.inputs["subject"].get()
            message = self.body.get("1.0", tk.END)
            
            # Validate inputs
            if not all([sender, password, recipient, subject, message.strip()]):
                messagebox.showerror("Error", "All fields are required")
                return
                
            self.status_var.set("Sending email...")
            
            # Send email
            EmailService.send_email(
                sender, 
                password, 
                recipient, 
                subject, 
                message, 
                self.attachment_path
            )
            
            # Clear form on success
            self.clear_form()
            messagebox.showinfo("Success", "Email sent successfully!")
            self.status_var.set("Email sent successfully")
            
        except Exception as e:
            messagebox.showerror("Send Error", str(e))
            self.status_var.set(f"Error: {str(e)}")

    def load_inbox_threaded(self):
        threading.Thread(target=self.load_inbox, daemon=True).start()

    def load_inbox(self):
        try:
            email_user = self.inputs["sender_email"].get()
            email_pass = self.inputs["sender_password"].get()
            
            if not email_user or not email_pass:
                messagebox.showerror("Error", "Please enter your email and password")
                return
                
            self.status_var.set("Loading inbox...")
            
            # Clear existing items
            for item in self.inbox_list.get_children():
                self.inbox_list.delete(item)
            
            # Fetch emails
            self.email_data = EmailService.fetch_emails(email_user, email_pass)
            
            # Add to list
            for idx, email in enumerate(self.email_data):
                self.inbox_list.insert(
                    "", 
                    "end", 
                    values=(email["from"], email["subject"]),
                    tags=('oddrow' if idx % 2 == 0 else 'evenrow',)
                )
            
            # Configure row colors
            self.inbox_list.tag_configure('oddrow', background='#f0f0f0')
            self.inbox_list.tag_configure('evenrow', background='#ffffff')
            
            self.status_var.set(f"Inbox loaded: {len(self.email_data)} emails")
            
        except Exception as e:
            messagebox.showerror("Inbox Error", str(e))
            self.status_var.set(f"Error: {str(e)}")

    def show_message_detail(self, event):
        selected = self.inbox_list.selection()
        if not selected:
            return
            
        item = self.inbox_list.item(selected[0])
        index = self.inbox_list.index(selected[0])
        
        if index < len(self.email_data):
            email = self.email_data[index]
            
            # Create a dialog to show the full message
            dialog = tk.Toplevel(self.root)
            dialog.title("Email Details")
            dialog.geometry("600x400")
            dialog.transient(self.root)
            dialog.grab_set()
            
            # Header
            header_frame = ttk.Frame(dialog, padding=10)
            header_frame.pack(fill='x')
            
            ttk.Label(
                header_frame, 
                text=f"From: {email['from']}", 
                font=("Arial", 10, "bold")
            ).pack(anchor='w')
            
            ttk.Label(
                header_frame, 
                text=f"Subject: {email['subject']}", 
                font=("Arial", 9)
            ).pack(anchor='w', pady=(0, 5))
            
            ttk.Separator(dialog).pack(fill='x')
            
            # Body
            body_frame = ttk.Frame(dialog)
            body_frame.pack(fill='both', expand=True)
            
            text = tk.Text(
                body_frame, 
                wrap='word', 
                padx=10, 
                pady=10
            )
            text.insert("1.0", email['body'])
            text.config(state='disabled')
            
            scrollbar = ttk.Scrollbar(body_frame, command=text.yview)
            text.config(yscrollcommand=scrollbar.set)
            
            text.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
            
            # Footer buttons
            footer_frame = ttk.Frame(dialog, padding=10)
            footer_frame.pack(fill='x')
            
            ttk.Button(
                footer_frame, 
                text="Reply", 
                command=lambda: self.prepare_reply(email),
                width=10
            ).pack(side='right', padx=5)
            
            ttk.Button(
                footer_frame, 
                text="Close", 
                command=dialog.destroy,
                width=10
            ).pack(side='right')

    def prepare_reply(self, original_email):
        # Auto-fill reply form
        self.inputs["recipient_email"].delete(0, tk.END)
        self.inputs["recipient_email"].insert(0, original_email["from"])
        
        self.inputs["subject"].delete(0, tk.END)
        self.inputs["subject"].insert(0, f"Re: {original_email['subject']}")
        
        self.body.delete("1.0", tk.END)
        self.body.insert(
            "1.0", 
            f"\n\n----- Original Message -----\n"
            f"From: {original_email['from']}\n"
            f"Subject: {original_email['subject']}\n\n"
            f"{original_email['body'][:500]}{'...' if len(original_email['body']) > 500 else ''}"
        )
        
        self.status_var.set("Reply form prepared")

if __name__ == "__main__":
    root = tk.Tk()
    app = EmailApp(root)
    root.mainloop()
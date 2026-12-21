from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_email_pdf(recipient, subject, body, output_path="email_preview.pdf"):
    c = canvas.Canvas(output_path, pagesize=letter)
    c.setFont("Helvetica", 12)
    y_position = 750
    
    # Header information
    c.drawString(100, y_position, f"To: {recipient}")
    y_position -= 20
    c.drawString(100, y_position, f"Subject: {subject}")
    y_position -= 30
    
    # Email body
    text = c.beginText(100, y_position)
    text.setFont("Helvetica", 12)
    text.setTextOrigin(100, y_position)
    
    lines = body.splitlines()
    for line in lines:
        if y_position < 50:  # Add new page if needed
            c.drawText(text)
            c.showPage()
            y_position = 750
            text = c.beginText(100, y_position)
            text.setFont("Helvetica", 12)
        
        text.textLine(line)
        y_position -= 15
    
    c.drawText(text)
    c.save()
    return output_path
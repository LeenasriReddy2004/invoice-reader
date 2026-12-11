
import fitz

# Create a new PDF document
pdf = fitz.open()

# Add a page
page = pdf.new_page()

# Sample invoice details
invoice_text = """
ABC OFFICE SUPPLIES
Hyderabad, Telangana, India

INVOICE

Invoice Number: INV-2026-001
Invoice Date: 08/12/2026
Due Date: 18/12/2026

Bill To: SmartDocs Technologies

Description       Quantity    Amount
Office Paper      10          2000.00
Printer Ink       2           1500.00

Subtotal: 3500.00
Tax: 630.00
Grand Total: 4130.00

Payment Terms: Net 10 Days
"""

# Add invoice text to the PDF
page.insert_text(
    (60, 70),
    invoice_text,
    fontsize=12,
    fontname="helv",
    lineheight=1.6
)

# Save the PDF
pdf.save("sample_invoice.pdf")
pdf.close()

print("Sample invoice PDF created successfully!")

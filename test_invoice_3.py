
import fitz

pdf = fitz.open()
page = pdf.new_page()

invoice_text = """
GLOBAL TECH SUPPLIES
Hyderabad, Telangana, India

INVOICE

Invoice Number: INV-2026-003
Invoice Date: 10/12/2026
Due Date: 20/12/2026

Bill To: SmartDocs Technologies

Description       Quantity    Amount
Keyboard          2           2000.00
Mouse             2           1000.00

Subtotal: 3000.00
Tax: 540.00
Grand Total: 4000.00

Payment Terms: Net 10 Days
"""

page.insert_text(
    (60, 70),
    invoice_text,
    fontsize=12,
    fontname="helv",
    lineheight=1.6
)

pdf.save("test_invoice_3.pdf")
pdf.close()

print("Test invoice 3 created successfully!")

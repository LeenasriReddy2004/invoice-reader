
import fitz

pdf = fitz.open()
page = pdf.new_page()

invoice_text = """
XYZ STATIONERY SUPPLIERS
Hyderabad, Telangana, India

INVOICE

Invoice Date: 09/12/2026
Due Date: 19/12/2026

Bill To: SmartDocs Technologies

Description       Quantity    Amount
Notebooks         5           500.00
Pens              10          200.00

Subtotal: 700.00
Tax: 126.00
Grand Total: 826.00

Payment Terms: Net 10 Days
"""

page.insert_text(
    (60, 70),
    invoice_text,
    fontsize=12,
    fontname="helv",
    lineheight=1.6
)

pdf.save("test_invoice_2.pdf")
pdf.close()

print("Test invoice 2 created successfully!")

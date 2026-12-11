
import streamlit as st
import pymupdf as fitz
import pytesseract
import pandas as pd
import re
import io
import shutil
from PIL import Image
from datetime import datetime

# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="SmartDocs Invoice Reader",
    page_icon="📄",
    layout="wide"
)

st.title("📄 SmartDocs Invoice Reader")

st.write(
    "Upload invoice PDFs or images to extract important details "
    "and identify documents that need human review."
)

# --------------------------------------------------
# TESSERACT OCR SETTINGS
# --------------------------------------------------

tesseract_path = shutil.which("tesseract")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
else:
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

# --------------------------------------------------
# READ PDF OR IMAGE
# --------------------------------------------------

def read_invoice(uploaded_file):

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):

        document = fitz.open(
            stream=file_bytes,
            filetype="pdf"
        )

        pages_text = []

        try:
            for page in document:

                text = page.get_text().strip()

                # Use OCR when PDF text is unavailable
                if len(text) < 30:

                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2)
                    )

                    image = Image.open(
                        io.BytesIO(pix.tobytes("png"))
                    )

                    text = pytesseract.image_to_string(image)

                pages_text.append(text)

        finally:
            document.close()

        return "\n".join(pages_text)

    image = Image.open(io.BytesIO(file_bytes))

    return pytesseract.image_to_string(image)

# --------------------------------------------------
# HELPER: CONVERT AMOUNT TO NUMBER
# --------------------------------------------------

def parse_amount(value):

    if value is None or value == "":
        return None

    try:
        cleaned_value = str(value).replace(",", "").strip()
        return float(cleaned_value)

    except (ValueError, AttributeError):
        return None

# --------------------------------------------------
# HELPER: VALIDATE DATE
# --------------------------------------------------

def is_valid_date(value):

    if not value:
        return False

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%Y/%m/%d",
        "%Y-%m-%d"
    ]

    for date_format in formats:

        try:
            datetime.strptime(value, date_format)
            return True

        except ValueError:
            continue

    return False

# --------------------------------------------------
# EXTRACT INVOICE INFORMATION
# --------------------------------------------------

def extract_invoice_data(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Extract vendor
    vendor = ""

    ignored_vendor_names = (
        "invoice",
        "tax invoice",
        "bill to",
        "ship to"
    )

    for line in lines:

        if line.lower() not in ignored_vendor_names:
            vendor = line
            break

    # Extract invoice number
    invoice_number = ""

    invoice_pattern = re.compile(
        r"^(?:invoice\s*(?:number|no\.?|#)|inv\s*#)"
        r"\s*[:\-]?\s*([A-Z0-9][A-Z0-9./\-]*)$",
        re.IGNORECASE
    )

    for line in lines:

        match = invoice_pattern.match(line)

        if match:
            invoice_number = match.group(1)
            break

    # Extract dates
    dates = re.findall(
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
        r"|\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b",
        text
    )

    invoice_date = dates[0] if dates else ""
    due_date = dates[1] if len(dates) > 1 else ""

    # Extract grand total
    total = ""

    total_pattern = re.compile(
        r"^\s*(?:grand\s+total|total\s+due|amount\s+due|invoice\s+total)"
        r"\s*[:\-]?\s*(?:₹|Rs\.?|INR|\$)?\s*([\d,]+(?:\.\d{1,2})?)\s*$",
        re.IGNORECASE
    )

    fallback_total_pattern = re.compile(
        r"^\s*total\s*[:\-]\s*(?:₹|Rs\.?|INR|\$)?"
        r"\s*([\d,]+(?:\.\d{1,2})?)\s*$",
        re.IGNORECASE
    )

    for line in lines:

        match = total_pattern.match(line)

        if match:
            total = match.group(1).replace(",", "")
            break

    if not total:

        for line in lines:

            match = fallback_total_pattern.match(line)

            if match:
                total = match.group(1).replace(",", "")
                break

    # Extract subtotal
    subtotal = ""

    subtotal_match = re.search(
        r"^\s*subtotal\s*[:\-]?\s*(?:₹|Rs\.?|INR|\$)?"
        r"\s*([\d,]+(?:\.\d{1,2})?)\s*$",
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if subtotal_match:
        subtotal = subtotal_match.group(1).replace(",", "")

    # Extract tax
    tax = ""

    tax_match = re.search(
        r"^\s*tax\s*[:\-]?\s*(?:₹|Rs\.?|INR|\$)?"
        r"\s*([\d,]+(?:\.\d{1,2})?)\s*$",
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if tax_match:
        tax = tax_match.group(1).replace(",", "")

    # Extract line items
    line_items = []

    item_pattern = re.compile(
        r"^(.+?)\s+"
        r"(\d+(?:\.\d+)?)\s+"
        r"(?:₹|Rs\.?|INR|\$)?\s*"
        r"([\d,]+\.\d{2})$",
        re.IGNORECASE
    )

    excluded_labels = (
        "tax",
        "subtotal",
        "grand total",
        "total",
        "invoice",
        "payment",
        "bill to",
        "description"
    )

    for line in lines:

        if line.lower().startswith(excluded_labels):
            continue

        match = item_pattern.match(line)

        if match:

            line_items.append({
                "Description": match.group(1).strip(),
                "Quantity": match.group(2),
                "Amount": match.group(3).replace(",", "")
            })

    return {
        "Vendor": vendor,
        "Invoice Number": invoice_number,
        "Invoice Date": invoice_date,
        "Due Date": due_date,
        "Total": total,
        "Subtotal": subtotal,
        "Tax": tax,
        "Line Items": line_items
    }

# --------------------------------------------------
# VALIDATE INVOICE
# --------------------------------------------------

def check_invoice(data, seen_invoices, extracted_text):

    warnings = []

    # Check required fields
    required_fields = [
        "Vendor",
        "Invoice Number",
        "Invoice Date",
        "Total"
    ]

    for field in required_fields:

        if not data[field]:
            warnings.append(f"Missing {field}")

    # Check document type
    if not re.search(r"\binvoice\b", extracted_text, re.IGNORECASE):

        warnings.append(
            "Document may not be an invoice. Human verification required."
        )

    # Check duplicate invoices
    duplicate_key = (
        data["Vendor"].strip().lower(),
        data["Invoice Number"].strip().lower()
    )

    if data["Invoice Number"] and duplicate_key in seen_invoices:

        warnings.append("Possible duplicate invoice")

    if data["Invoice Number"] and data["Vendor"]:
        seen_invoices.add(duplicate_key)

    # Check line items
    if not data["Line Items"]:

        warnings.append("No line items detected")

    # Check invoice date
    if data["Invoice Date"] and not is_valid_date(data["Invoice Date"]):

        warnings.append("Invalid invoice date")

    # Check due date
    if not data["Due Date"]:

        warnings.append("Due date not detected")

    elif not is_valid_date(data["Due Date"]):

        warnings.append("Invalid due date")

    # Check amounts
    subtotal_value = parse_amount(data["Subtotal"])
    total_value = parse_amount(data["Total"])
    tax_value = parse_amount(data["Tax"])

    # Check line item sum vs subtotal
    item_sum = sum(
        parse_amount(item["Amount"]) or 0
        for item in data["Line Items"]
    )

    if subtotal_value is not None and data["Line Items"]:

        if abs(item_sum - subtotal_value) > 0.01:

            warnings.append(
                "Line item amounts do not match the subtotal"
            )

    # Check subtotal + tax vs grand total
    if (
        subtotal_value is not None
        and tax_value is not None
        and total_value is not None
    ):

        calculated_total = subtotal_value + tax_value

        if abs(calculated_total - total_value) > 0.01:

            warnings.append(
                "Subtotal plus tax does not match the grand total"
            )

    return warnings

# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

uploaded_files = st.file_uploader(
    "Upload invoice PDFs or images",
    type=["pdf", "png", "jpg", "jpeg"],
    accept_multiple_files=True
)

# --------------------------------------------------
# PROCESS UPLOADED INVOICES
# --------------------------------------------------

if uploaded_files:

    seen_invoices = set()
    results = []

    for uploaded_file in uploaded_files:

        st.divider()

        st.subheader(f"📄 {uploaded_file.name}")

        try:

            # Read uploaded document
            extracted_text = read_invoice(uploaded_file)

            # Extract information
            data = extract_invoice_data(extracted_text)

            # Validate information
            warnings = check_invoice(
                data,
                seen_invoices,
                extracted_text
            )

            # Display extracted information
            st.write("### Extracted information")

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Vendor:**",
                    data["Vendor"] or "Not found"
                )

                st.write(
                    "**Invoice Number:**",
                    data["Invoice Number"] or "Not found"
                )

                st.write(
                    "**Invoice Date:**",
                    data["Invoice Date"] or "Not found"
                )

                st.write(
                    "**Subtotal:**",
                    data["Subtotal"] or "Not found"
                )

            with col2:

                st.write(
                    "**Due Date:**",
                    data["Due Date"] or "Not found"
                )

                st.write(
                    "**Tax:**",
                    data["Tax"] or "Not found"
                )

                st.write(
                    "**Total:**",
                    data["Total"] or "Not found"
                )

                st.write(
                    "**Line Items:**",
                    len(data["Line Items"])
                )

            # Display validation status
            if warnings:

                st.error("⚠️ Needs human review")

                for warning in warnings:
                    st.write(f"- {warning}")

                status = "Needs human review"

            else:

                st.success(
                    "No basic validation issues detected"
                )

                st.info(
                    "This is not payment approval. "
                    "A person must verify the invoice."
                )

                status = "Ready for human verification"

            # Display line items
            with st.expander("View extracted line items"):

                if data["Line Items"]:

                    st.dataframe(
                        pd.DataFrame(data["Line Items"]),
                        width="stretch"
                    )

                else:

                    st.write("No line items detected.")

            # Display original text
            with st.expander("View original extracted text"):

                st.text(
                    extracted_text or "No text could be extracted."
                )

            # Add results to summary
            results.append({

                "Filename": uploaded_file.name,
                "Vendor": data["Vendor"],
                "Invoice Number": data["Invoice Number"],
                "Invoice Date": data["Invoice Date"],
                "Due Date": data["Due Date"],
                "Subtotal": data["Subtotal"],
                "Tax": data["Tax"],
                "Total": data["Total"],
                "Line Items": len(data["Line Items"]),
                "Status": status,
                "Warnings": "; ".join(warnings)

            })

        except Exception as error:

            st.error(
                f"Could not process this invoice: {error}"
            )

            results.append({
                "Filename": uploaded_file.name,
                "Vendor": "",
                "Invoice Number": "",
                "Invoice Date": "",
                "Due Date": "",
                "Subtotal": "",
                "Tax": "",
                "Total": "",
                "Line Items": 0,
                "Status": "Processing error - Needs human review",
                "Warnings": str(error)
            })

    # --------------------------------------------------
    # INVOICE SUMMARY AND CSV REPORT
    # --------------------------------------------------

    if results:

        st.divider()

        st.subheader("📊 Invoice summary")

        summary = pd.DataFrame(results)

        st.dataframe(
            summary,
            width="stretch"
        )

        # Summary metrics
        total_invoices = len(results)

        review_count = sum(
            1 for result in results
            if "review" in result["Status"].lower()
            or "error" in result["Status"].lower()
        )

        ready_count = total_invoices - review_count

        col1, col2, col3 = st.columns(3)

        col1.metric("Total invoices", total_invoices)
        col2.metric("Needs human review", review_count)
        col3.metric("Ready for verification", ready_count)

        # CSV download
        csv_data = summary.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download invoice report (CSV)",
            data=csv_data,
            file_name="invoice_report.csv",
            mime="text/csv"
        )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Prototype only: extracted values must be checked by a human. "
    "This application does not approve or pay invoices."
)

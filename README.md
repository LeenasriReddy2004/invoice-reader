# The Invoice That Almost Got Paid: Leenasri Reddy Basireddygari

## The problem, in my words

The idea behind this project is to make invoice checking easier and reduce mistakes during payment processing.

A city council receives many supplier invoices every week. Checking each invoice manually takes time, and mistakes like missing details, incorrect totals, or duplicate invoices can happen.

So, I built a simple web application where users can upload invoices and check their important details. The application also highlights problems that need to be checked by a human before moving forward.

## Questions I asked (and the answers), and questions I'd still ask

Before building a real solution, I would like to understand a few things from the council:

- What types of invoices do you receive most often?
- Do you receive scanned invoices or only digital PDFs?
- How do you currently check whether an invoice has already been submitted?
- Which invoice details are most important before payment?
- Who should review an invoice when something looks incorrect?

I did not receive answers to these questions, so I made some assumptions while building the prototype.

## Assumptions I made

- Users will upload invoices in PDF or supported image formats.
- The application should extract details such as vendor name, invoice number, dates, line items, subtotal, tax, and total.
- Missing details should be highlighted.
- Possible duplicate invoices should be flagged.
- Incorrect calculations should be sent for human review.
- The application should help with checking invoices, not approve or make payments automatically.
- The first version should be simple and easy for an accounts clerk to use.

## What I built and how to run it

I built a simple invoice reader using Python and Streamlit.

The application allows users to:

- Upload invoice files.
- Extract important invoice details.
- View vendor name, invoice number, dates, and line items.
- Check subtotal, tax, and grand total.
- Identify missing information.
- Detect possible duplicate invoices uploaded together.
- Highlight invoices with calculation errors.
- Download an invoice summary as a CSV file.

### Technologies used

- **Python** – Main programming language.
- **Streamlit** – To build the web application.
- **PyMuPDF** – To read text from PDF invoices.
- **Tesseract OCR** – To help read text from scanned invoices.
- **Pandas** – To organize invoice data.
- **Regular Expressions** – To identify invoice details from extracted text.

### How to run the project

1. Install Python.
2. Open the project folder in PowerShell.
3. Create and activate a virtual environment if needed:

   `python -m venv .venv`

   `.venv\Scripts\Activate.ps1`

4. Install the required packages:

   `python -m pip install -r requirements.txt`

5. Run the application:

   `python -m streamlit run app.py`

6. Open the local web address shown in PowerShell.

**Note:** Scanned invoice OCR requires Tesseract OCR to be installed separately on the computer.

## How I checked it works

I tested the application using five invoice test cases to check how it handles different situations.

1. **Normal invoice:** The application extracted the details and the basic calculations matched. No basic validation issues were detected.
2. **Missing invoice number:** The application identified the missing invoice number and asked for human review.
3. **Incorrect total:** The application detected that the subtotal and tax did not match the grand total.
4. **Duplicate invoice:** The application identified a copied invoice uploaded in the same batch and displayed a possible duplicate warning.
5. **Messy invoice:** The application detected the incorrect total and flagged the invoice for human review. It also showed a duplicate warning because the same vendor and invoice number were already present in the batch.

I recorded the results of these tests in `verification_log.txt`.

I also ran automated tests using:

`python -m pytest -v`

The two tests passed successfully.

## Known limitations

- Duplicate detection currently works only for invoices uploaded together in the same batch. It does not maintain a permanent history of previously uploaded invoices.
- Invoice extraction uses regular expressions and OCR, so some invoice formats may need manual correction.
- Scanned invoice processing requires Tesseract OCR to be installed separately.
- Some unusual invoice layouts may not be extracted correctly.
- The application is a prototype and does not approve or process payments.
- All extracted information should be checked by a human before any payment decision.

## How I used AI tools

I used ChatGPT during development to understand the requirements, get help with coding, troubleshoot errors, and improve the project.

I also used it to understand how to test the application and prepare the project documentation.

I reviewed the code, ran the application, and tested it using sample invoices. I am responsible for the final code and the project I submit.

## What I'd do next with more time

If I had more time, I would like to:

- Store invoice details in a database.
- Improve reading accuracy for scanned and unclear invoices.
- Check for duplicate invoices across previous uploads.
- Support more invoice formats.
- Add login access for different users.
- Write more automated tests to check the extraction and validation features.
- Improve the application interface and make it easier for accounts teams to use.

## Demo: 3–5 minute video

I will add a demo video link after recording a walkthrough of the application.

**Demo link:** [Watch my project demonstration](https://drive.google.com/file/d/1G94qK9a36FUBwaDXzgC1p_7tp5E2DidF/view?usp=sharing)
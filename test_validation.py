
def test_valid_invoice_total():
    subtotal = 700.00
    tax = 126.00
    grand_total = 826.00

    assert round(subtotal + tax, 2) == grand_total


def test_invalid_invoice_total():
    subtotal = 3000.00
    tax = 540.00
    grand_total = 4000.00

    assert round(subtotal + tax, 2) != grand_total

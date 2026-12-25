def invoice_total(price, tax_rate):
    tax = price * tax_rate
    total = price + tax
    return total

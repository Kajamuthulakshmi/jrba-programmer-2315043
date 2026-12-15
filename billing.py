# billing.py - Vaigai Parcel Service monthly billing (written by the previous programmer)
import math

GST_PERCENT = 18          # GST is 18% of the amount after discount, rounded down
VOLUMETRIC_DIVISOR = 5000 # volumetric weight (kg) = length x width x height (cm) / 5000
DISCOUNT_SLABS = [(20000, 10), (5000, 5)]  # (monthly amount from, discount %)


def round_up_kg(weight_kg):
    """Round a weight UP to the next whole kg. The minimum is 1 kg."""
    kg = math.ceil(weight_kg)
    return max(kg, 1)


def chargeable_weight(actual_kg, length_cm, width_cm, height_cm):
    """Return the HIGHER of the actual weight and the volumetric weight, rounded up."""
    volumetric = length_cm * width_cm * height_cm / VOLUMETRIC_DIVISOR
    return round_up_kg(max(actual_kg, volumetric))


def parse_amount(text):
    """Turn text such as 'Rs 1,250' or ' 980 ' into the whole number 1250 or 980."""
    cleaned = text.replace("Rs", "").replace(",", "").strip()
    return int(cleaned)


def discount_percent(monthly_amount):
    """10% from Rs 20,000; 5% from Rs 5,000; otherwise 0."""
    for minimum, percent in DISCOUNT_SLABS:
        if monthly_amount >= minimum:
            return percent
    return 0


def add_line(description, amount, lines=None):
    """Add one invoice line to lines and return lines. With no lines given, start a new list."""
    if lines is None:
        lines = []
    lines.append({"description": description, "amount": amount})
    return lines


def invoice_total(lines):
    """Return subtotal, discount, GST and total for a list of invoice lines."""
    subtotal = 0
    for i in range(1, len(lines)):
        subtotal += lines[i]["amount"]
    discount = subtotal * discount_percent(subtotal) // 100
    taxable = subtotal - discount
    gst = taxable * GST_PERCENT // 100
    return {"subtotal": subtotal, "discount": discount, "gst": gst, "total": taxable + gst}

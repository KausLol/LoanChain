import re
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from typing import Optional

_d = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
]

_p = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8],
]

_inv = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]

def is_valid_aadhaar_verhoeff(aadhaar: str) -> bool:
    clean = re.sub(r"[\s\-]", "", aadhaar)
    if not re.match(r"^\d{12}$", clean):
        return False
    c = 0
    for i, item in enumerate(reversed(clean)):
        c = _d[c][_p[i % 8][int(item)]]
    return c == 0

def mask_aadhaar(aadhaar: str) -> str:
    clean = re.sub(r"[\s\-]", "", aadhaar)
    if len(clean) >= 4:
        return f"XXXX XXXX {clean[-4:]}"
    return "XXXX XXXX XXXX"

PAN_REGEX = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")

def is_valid_pan(pan: str) -> bool:
    clean = pan.strip().upper()
    return bool(PAN_REGEX.match(clean))

def is_individual_pan(pan: str) -> bool:
    clean = pan.strip().upper()
    return is_valid_pan(clean) and clean[3] == "P"

def mask_pan(pan: str) -> str:
    clean = pan.strip().upper()
    if len(clean) == 10:
        return f"{clean[:5]}****{clean[-1]}"
    return "ABCDE****F"

IFSC_REGEX = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")

def is_valid_ifsc(ifsc: str) -> bool:
    return bool(IFSC_REGEX.match(ifsc.strip().upper()))

def is_valid_account_number(acc: str) -> bool:
    clean = re.sub(r"[\s\-]", "", acc)
    if re.match(r"^[X\d]{9,18}$", clean, re.IGNORECASE):
        return True
    return bool(re.match(r"^\d{9,18}$", clean))

def mask_account_number(acc: str) -> str:
    clean = re.sub(r"[\s\-]", "", acc)
    if len(clean) > 4:
        return "X" * (len(clean) - 4) + clean[-4:]
    return "XXXXXX" + clean

def normalize_money(text: str) -> Optional[Decimal]:
    if not text:
        return None
    clean = re.sub(r"[₹\$\€\£]|INR|Rs\.?|/-|\s", "", text, flags=re.IGNORECASE)
    clean = clean.replace(",", "")
    try:
        val = Decimal(clean)
        return val.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return None

DATE_FORMATS = [
    "%d-%m-%Y",
    "%d/%m/%Y",
    "%Y-%m-%d",
    "%d %B %Y",
    "%d %b %Y",
    "%d-%b-%Y",
    "%d-%B-%Y",
    "%B %Y",
    "%b %Y",
    "%m/%Y",
    "%m-%Y",
]

def normalize_date(text: str) -> Optional[str]:
    if not text:
        return None
    clean = text.strip()
    for fmt in DATE_FORMATS:
        try:
            dt = datetime.strptime(clean, fmt)
            if "%d" in fmt:
                return dt.strftime("%Y-%m-%d")
            else:
                return dt.strftime("%Y-%m")
        except ValueError:
            continue
    return None

def calculate_months_between(date_str: str, ref_date: Optional[date] = None) -> int:
    if ref_date is None:
        ref_date = date.today()
    try:
        if len(date_str) == 7:
            d = datetime.strptime(date_str, "%Y-%m").date()
        else:
            d = datetime.strptime(date_str[:10], "%Y-%m-%d").date()
        return (ref_date.year - d.year) * 12 + (ref_date.month - d.month)
    except Exception:
        return 0

HONORIFICS = ["MR", "MRS", "MS", "DR", "SHRI", "SMT", "KUMAR", "KUMARI"]

def normalize_name(text: str) -> str:
    if not text:
        return ""
    words = re.sub(r"[^\w\s]", "", text).upper().split()
    filtered = [w for w in words if w not in HONORIFICS]
    return " ".join(filtered)

import pandas as pd
from pathlib import Path
import random
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).parent

REAL_FILE = BASE_DIR / "Followupbase.xlsx"
FAKE_FILE = BASE_DIR / "Followupbase_EXAMPLE.xlsx"

print("Lendo Excel real...")
df = pd.read_excel(REAL_FILE, sheet_name="Sheet1", header=1)

N = len(df)

# =========================
# HELPERS
# =========================
def seq(prefix, i):
    return f"{prefix}{10000 + i}"

def random_date():
    start = datetime(2023, 1, 1)
    return start + timedelta(days=random.randint(0, 365))

# =========================
# EXPLICIT SENSITIVE COLUMNS
# =========================
SENSITIVE_IDS = {
    "SO_NUMBER": "SO",
    "PO_NUMBER": "PO",
    "INVC_NUMBER": "INV",
    "INV_ITEM": "IT",
    "AIRWAY_BILL": "AWB",
    "COMPANY_REF_NUMBER": "REF",
    "PN": "PN",
}

SENSITIVE_TEXT = {
    "SALESPERSON_NAME",
    "REPLYTO",
    "BILL_NAME",
    "NOTES",
}

SENSITIVE_DATES = {
    "INVOICE_DATE",
}

# =========================
# APPLY MASKING
# =========================
for col in df.columns:

    # IDs / codes
    if col in SENSITIVE_IDS:
        df[col] = [seq(SENSITIVE_IDS[col], i) for i in range(N)]
        continue

    # Explicit text fields
    if col in SENSITIVE_TEXT:
        df[col] = "REDACTED"
        continue

    # Explicit date fields
    if col in SENSITIVE_DATES:
        df[col] = [random_date().date() for _ in range(N)]
        continue

    # Generic date detection
    if "DATE" in col.upper():
        df[col] = [random_date().date() for _ in range(N)]
        continue

    # Numbers → neutral
    if df[col].dtype != "object":
        df[col] = df[col].apply(
            lambda _: random.choice([0, 1, 5, 10, 25, 50, 100])
        )
        continue

    # SAFETY NET: any remaining text
    df[col] = "REDACTED"

# =========================
# SAVE
# =========================
print("Salvando Excel fake SEGURO...")
df.to_excel(FAKE_FILE, index=False)
print("OK! Arquivo seguro criado:", FAKE_FILE)

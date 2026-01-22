from pathlib import Path
import pandas as pd
import numpy as np
import datetime as dt

# =====================
# CONFIG
# =====================
BASE_DIR = Path(__file__).parent
FOLLOWUP_PATH = BASE_DIR / "Followupbase_EXAMPLE.xlsx"
OUT_PARQUET = BASE_DIR / "followup_FINAL.parquet"

print("Lendo Followupbase.xlsx...")

df = pd.read_excel(FOLLOWUP_PATH, sheet_name="Sheet1", header=1)

# =====================
# 1) Corrigir tipos "quebrados" (datetime.time) e NaNs de texto
# =====================
for c in df.columns:
    if df[c].dtype == "object":
        df[c] = df[c].apply(lambda x: x.strftime("%H:%M:%S") if isinstance(x, dt.time) else x)

# =====================
# 2) Forçar colunas duplicadas tipo "ENTRY_DATE.1" e qualquer "....1" como TEXTO
#    (essas são as que mais dão problema no parquet)
# =====================
for c in df.columns:
    if isinstance(c, str) and c.endswith(".1"):
        df[c] = df[c].astype(str).replace("NaT", "").replace("nan", "").replace("None", "")

# =====================
# 3) Conversões (somente nas colunas "principais", não nas .1)
# =====================
date_cols = ["NEXT_SHIP_DATE", "CUST_SHIP_DATE", "INVOICE_DATE", "ENTRY_DATE", "ARRIVAL_DATE", "PO_NDEL_DATE"]
for c in date_cols:
    if c in df.columns:
        df[c] = pd.to_datetime(df[c], errors="coerce")

num_cols = ["QTY_ORDERED", "QTY_INV", "PENDING", "UNIT_PRICE", "Ext Price"]
for c in num_cols:
    if c in df.columns:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

# limpa texto
for c in df.columns:
    if df[c].dtype == "object":
        df[c] = df[c].fillna("")

today = pd.Timestamp.today().normalize()

# =====================
# CÁLCULOS (exemplo)
# =====================
df["BW_open_cliente"] = np.where(
    (df["STATUS_CODE"].isin(["CLOSED", "CANCELLED"])) |
    ((df["QTY_ORDERED"] - df["QTY_INV"]) <= 0),
    1,
    0
)

df["BY_atraso_cliente"] = np.where(
    (df["BW_open_cliente"] == 0) &
    ((today - df["CUST_SHIP_DATE"]).dt.days > 0),
    "Delay",
    "On time"
)

df["CA_dias_atraso"] = np.where(
    df["BW_open_cliente"] == 1,
    "",
    (today - df["CUST_SHIP_DATE"]).dt.days
)

# =====================
# SALVAR PARQUET
# =====================
print("Salvando followup_FINAL.parquet...")

for c in df.columns:
    if df[c].dtype == "object":
        df[c] = df[c].astype(str).replace({"nan": "", "None": "", "NaT": ""})

df.to_parquet(OUT_PARQUET, index=False)
print("OK! Arquivo gerado:", OUT_PARQUET)


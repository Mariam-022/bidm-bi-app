"""Clean the raw UCI Online Retail CSV. Usage: python prepare_data.py raw.csv"""
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1], encoding="latin1", dtype={"InvoiceNo": str, "StockCode": str}).drop_duplicates()
# keep real products (drops postage, fees, manual adjustments) with a positive price
df = df[df.StockCode.str.match(r"\d{5}") & (df.UnitPrice > 0)].dropna(subset=["Description"])
# negative quantities are valid only on cancellation invoices ("C...")
df = df[(df.Quantity > 0) | df.InvoiceNo.str.startswith("C")]
df["InvoiceDate"] = pd.to_datetime(df.InvoiceDate, format="%m/%d/%Y %H:%M")
df["Revenue"] = (df.Quantity * df.UnitPrice).round(2)
df["CustomerType"] = df.CustomerID.notna().map({True: "Registered", False: "Guest"})
df.to_csv("data/online_retail_clean.csv.gz", index=False)
print(len(df))

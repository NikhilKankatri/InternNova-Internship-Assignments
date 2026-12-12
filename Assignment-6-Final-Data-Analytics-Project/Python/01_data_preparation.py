# Task 3: Dataset selection, inspection and preparation
import os
import pandas as pd

pd.set_option("display.width", 130); pd.set_option("display.max_columns", None)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(BASE, "data", f)

cust = pd.read_csv(D("customers_raw.csv"))
trans = pd.read_csv(D("transactions_raw.csv"))
act = pd.read_csv(D("user_activity_raw.csv"))
mkt = pd.read_csv(D("marketing_campaigns_raw.csv"))
tables = {"customers": cust, "transactions": trans, "user_activity": act, "marketing_campaigns": mkt}

print("=== 1. DATA INSPECTION ===")
for name, df in tables.items():
    print(f"\n--- {name}: {df.shape[0]} rows x {df.shape[1]} columns ---")
    print(df.head(3).to_string(index=False))

print("\n=== 2. COLUMNS AND DATA TYPES (as read from the CSV) ===")
for name, df in tables.items():
    print(f"\n{name}:"); print(df.dtypes.to_string())

print("\n=== 3. MISSING VALUES ===")
for name, df in tables.items():
    m = df.isnull().sum(); print(f"{name}: total missing = {int(m.sum())}", m[m > 0].to_dict() if m.sum() else "")
print("\nRows with a missing value:"); print(cust[cust.isnull().any(axis=1)].to_string(index=False))

print("\n=== 4. DUPLICATES ===")
for name, df in tables.items():
    print(f"{name}: duplicate rows = {int(df.duplicated().sum())}, duplicate IDs = {int(df.iloc[:, 0].duplicated().sum())}")
print("\nDuplicate customer rows:"); print(cust[cust.Customer_ID.duplicated(keep=False)].to_string(index=False))

print("\n=== 5. INCORRECT / INCONSISTENT RECORDS ===")
trans["Revenue_Calculated"] = trans.Quantity * trans.Unit_Price - trans.Discount
bad_rev = trans[trans.Revenue != trans.Revenue_Calculated]
neg_disc = trans[trans.Discount < 0]
print("Discount values:", [int(v) for v in sorted(trans.Discount.unique())])
print(f"Negative discount rows: {len(neg_disc)}"); print(neg_disc.to_string(index=False))
print(f"Rows where Revenue != Quantity x Unit_Price - Discount: {len(bad_rev)}"); print(bad_rev.to_string(index=False))
print("Product -> Unit_Price pairs:", {p: int(v) for p, v in trans.groupby("Product").Unit_Price.first().items()})
print("Payment_Status values:", trans.Payment_Status.value_counts().to_dict())
print("Orphan Customer_IDs in transactions:", int((~trans.Customer_ID.isin(cust.Customer_ID)).sum()),
      "| in user_activity:", int((~act.Customer_ID.isin(cust.Customer_ID)).sum()))
print("Marketing rows with Clicks > Impressions:", int((mkt.Clicks > mkt.Impressions).sum()),
      "| Signups > Clicks:", int((mkt.Signups > mkt.Clicks).sum()))
print("Date ranges: signup", cust.Signup_Date.min(), "to", cust.Signup_Date.max(),
      "| transactions", trans.Transaction_Date.min(), "to", trans.Transaction_Date.max())

print("\n=== 6. CLEANING ===")
n0 = len(cust)
cust = cust.drop_duplicates().reset_index(drop=True)
print(f"Customers: removed {n0 - len(cust)} duplicate row -> {len(cust)} customers")
for col in ["Acquisition_Channel", "Device"]:
    k = int(cust[col].isnull().sum()); cust[col] = cust[col].fillna("Unknown"); print(f"Customers.{col}: {k} blank filled with 'Unknown'")
trans["Discount_Flag"] = trans.Discount.apply(lambda d: "Negative" if d < 0 else ("Discounted" if d > 0 else "None"))
trans["Revenue_Check"] = (trans.Revenue == trans.Revenue_Calculated).map({True: "Valid", False: "Check"})
print(f"Transactions: {int((trans.Revenue_Check == 'Check').sum())} rows flagged Revenue_Check = 'Check' and "
      f"{int((trans.Discount_Flag == 'Negative').sum())} flagged Negative discount; kept (flagged, not deleted) so totals match the source file")
for df, cols in ((cust, ["Signup_Date"]), (trans, ["Transaction_Date"]), (act, ["Activity_Date"]), (mkt, ["Campaign_Date"])):
    for c in cols: df[c] = pd.to_datetime(df[c])
print("Date columns converted to datetime.")

print("\n=== 7. PREPARATION FOR ANALYSIS (joined analysis tables) ===")
tx = trans.merge(cust, on="Customer_ID", how="left")
per_cust = cust.merge(trans.groupby("Customer_ID").agg(Transactions=("Transaction_ID", "count"), Revenue=("Revenue", "sum")).reset_index(), on="Customer_ID", how="left") \
    .merge(act.groupby("Customer_ID").agg(Logins=("Login_Count", "sum"), Avg_Session=("Session_Minutes", "mean"), Sessions=("Activity_ID", "count")).reset_index(), on="Customer_ID", how="left")
per_cust[["Transactions", "Revenue"]] = per_cust[["Transactions", "Revenue"]].fillna(0)
print("Transactions joined with customers:", tx.shape, "| missing Region after join:", int(tx.Region.isnull().sum()))
print("Customer-level table:", per_cust.shape)
print("Customers with no transaction:", int((per_cust.Transactions == 0).sum()))

cust.to_csv(D("customers_clean.csv"), index=False)
trans.to_csv(D("transactions_clean.csv"), index=False)
act.to_csv(D("user_activity_clean.csv"), index=False)
mkt.to_csv(D("marketing_campaigns_clean.csv"), index=False)
per_cust.to_csv(D("customer_level_analysis.csv"), index=False)
print("\nSaved: customers_clean, transactions_clean, user_activity_clean, marketing_campaigns_clean, customer_level_analysis (all in data/)")

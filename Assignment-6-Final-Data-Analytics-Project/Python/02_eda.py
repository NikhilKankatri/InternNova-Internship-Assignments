# Task 4: Exploratory Data Analysis
import os
import numpy as np
import pandas as pd

pd.set_option("display.width", 130); pd.set_option("display.max_columns", None); pd.set_option("display.float_format", "{:,.2f}".format)
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(BASE, "data", f)
cust = pd.read_csv(D("customers_clean.csv"), parse_dates=["Signup_Date"])
tr = pd.read_csv(D("transactions_clean.csv"), parse_dates=["Transaction_Date"])
act = pd.read_csv(D("user_activity_clean.csv"), parse_dates=["Activity_Date"])
mkt = pd.read_csv(D("marketing_campaigns_clean.csv"), parse_dates=["Campaign_Date"])
pc = pd.read_csv(D("customer_level_analysis.csv"))
tx = tr.merge(cust, on="Customer_ID")
TR = tr.Revenue.sum()

print("=== 1. DESCRIPTIVE STATISTICS ===")
print("\nTransactions (numeric):"); print(tr[["Quantity", "Unit_Price", "Discount", "Revenue"]].describe().T)
print("\nUser activity (numeric):"); print(act[["Login_Count", "Session_Minutes"]].describe().T)
print("\nMarketing campaigns (numeric):"); print(mkt[["Impressions", "Clicks", "Signups", "Campaign_Spend"]].describe().T)
print("\nCategorical counts (customers):")
for c in ["Country", "Region", "Age_Group", "Acquisition_Channel", "Device", "Customer_Type"]:
    vc = cust[c].value_counts(); print(f"{c}:", {k: f"{v} ({v / len(cust) * 100:.1f}%)" for k, v in vc.items()})
print("\nHeadline numbers:")
print(f"Customers {len(cust):,} | transactions {len(tr):,} | revenue {TR:,} | avg transaction {tr.Revenue.mean():,.2f} | median {tr.Revenue.median():,.0f}")
print(f"Buying customers {tx.Customer_ID.nunique()} ({tx.Customer_ID.nunique() / len(cust) * 100:.1f}%) | non-buyers {int((pc.Transactions == 0).sum())}")

print("\n=== 2. GROUP ANALYSIS ===")
prod = tr.groupby("Product").agg(Transactions=("Revenue", "size"), Revenue=("Revenue", "sum"), Avg_Revenue=("Revenue", "mean"), Avg_Qty=("Quantity", "mean"))
prod["Rev_Share_%"] = prod.Revenue / TR * 100; prod["Txn_Share_%"] = prod.Transactions / len(tr) * 100
print("\nBy product:"); print(prod.sort_values("Revenue", ascending=False))
ps = tr.groupby("Payment_Status").Revenue.agg(["size", "sum"]); ps["share_%"] = ps["sum"] / TR * 100
print("\nBy payment status:"); print(ps)
print("\nPayment status share of transactions by product (%):")
print((pd.crosstab(tr.Product, tr.Payment_Status, normalize="index") * 100).round(2))
for g in ["Region", "Acquisition_Channel", "Device", "Age_Group", "Country"]:
    t = tx.groupby(g).agg(Customers=("Customer_ID", "nunique"), Transactions=("Revenue", "size"), Revenue=("Revenue", "sum"), Avg_Txn=("Revenue", "mean"))
    t["Rev_per_buyer"] = t.Revenue / t.Customers; t["Rev_Share_%"] = t.Revenue / TR * 100
    print(f"\nRevenue by {g} (buyers only):"); print(t.sort_values("Revenue", ascending=False))
print("\nCustomers and buying rate by Acquisition_Channel:")
bc = cust.assign(Bought=cust.Customer_ID.isin(tr.Customer_ID)).groupby("Acquisition_Channel").agg(Customers=("Customer_ID", "size"), Buyers=("Bought", "sum"))
bc["Buy_rate_%"] = bc.Buyers / bc.Customers * 100; print(bc.sort_values("Customers", ascending=False))

print("\n=== 3. TIME TRENDS ===")
tr["Month"] = tr.Transaction_Date.dt.to_period("M").astype(str)
mon = tr.groupby("Month").agg(Transactions=("Revenue", "size"), Revenue=("Revenue", "sum"), Avg_Txn=("Revenue", "mean"))
mon["Customers_signed_up"] = cust.groupby(cust.Signup_Date.dt.to_period("M").astype(str)).size()
mon["MoM_growth_%"] = mon.Revenue.pct_change() * 100
print(mon)
ent = tr[tr.Product == "Enterprise"].groupby("Month").size(); print("\nEnterprise transactions per month:", ent.to_dict())
mm = tr.pivot_table(index="Month", columns="Product", values="Revenue", aggfunc="sum"); print("\nRevenue by month and product:"); print(mm)

print("\n=== 4. DISCOUNT ANALYSIS ===")
d = tr.groupby("Discount").agg(Transactions=("Revenue", "size"), Avg_Qty=("Quantity", "mean"), Avg_Revenue=("Revenue", "mean"), Revenue=("Revenue", "sum"))
print(d)
print(f"Discounted transactions: {(tr.Discount > 0).sum()} ({(tr.Discount > 0).mean() * 100:.1f}%) | total discount given: {tr.Discount[tr.Discount > 0].sum():,}")
print("Discount by product (share of discounted transactions %):"); print((tr.assign(D=tr.Discount > 0).groupby("Product").D.mean() * 100).round(1).to_dict())

print("\n=== 5. CORRELATION ANALYSIS ===")
print("\nTransaction level:"); print(tr[["Quantity", "Unit_Price", "Discount", "Revenue"]].corr().round(3))
cc = pc[["Transactions", "Revenue", "Logins", "Avg_Session", "Sessions"]]
print("\nCustomer level (all 1,000 customers):"); print(cc.corr().round(3))
print("\nMarketing level (daily campaign rows):"); print(mkt[["Impressions", "Clicks", "Signups", "Campaign_Spend"]].corr().round(3))
print("\nSpearman, Revenue vs Logins (customer level):", round(cc.Revenue.corr(cc.Logins, method="spearman"), 3))

print("\n=== 6. ENGAGEMENT ===")
fu = act.groupby("Feature_Used").agg(Sessions=("Activity_ID", "size"), Logins=("Login_Count", "sum"), Avg_Session_Min=("Session_Minutes", "mean")); print(fu.sort_values("Logins", ascending=False))
print("\nBuyers vs non-buyers:")
pc["Buyer"] = np.where(pc.Transactions > 0, "Buyer", "Non-buyer")
print(pc.groupby("Buyer").agg(Customers=("Customer_ID", "size"), Avg_Logins=("Logins", "mean"), Avg_Session=("Avg_Session", "mean"), Avg_Sessions=("Sessions", "mean")))
pc["Logins_band"] = pd.qcut(pc.Logins, 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
print("\nRevenue per customer by login quartile:"); print(pc.groupby("Logins_band", observed=True).agg(Customers=("Customer_ID", "size"), Avg_Revenue=("Revenue", "mean"), Buy_rate=("Transactions", lambda s: (s > 0).mean() * 100)))
print("\nActivity per customer: min", int(pc.Sessions.min()), "max", int(pc.Sessions.max()), "mean", round(pc.Sessions.mean(), 2))

print("\n=== 7. MARKETING EFFICIENCY BY CHANNEL ===")
mk = mkt.groupby("Channel").agg(Spend=("Campaign_Spend", "sum"), Impressions=("Impressions", "sum"), Clicks=("Clicks", "sum"), Signups=("Signups", "sum"))
mk["CTR_%"] = mk.Clicks / mk.Impressions * 100; mk["Signup_rate_%"] = mk.Signups / mk.Clicks * 100; mk["Cost_per_click"] = mk.Spend / mk.Clicks; mk["Cost_per_signup"] = mk.Spend / mk.Signups
print(mk.sort_values("Cost_per_signup"))
print(f"Total spend {mk.Spend.sum():,.2f} | total campaign signups {mk.Signups.sum():,} vs {len(cust):,} customers in customer file")
cust_ch = cust.Acquisition_Channel.value_counts(); mk["Customers_in_file"] = cust_ch
mk["Spend_per_customer"] = mk.Spend / mk.Customers_in_file; print("\nSpend per customer in the customer file:"); print(mk[["Spend", "Customers_in_file", "Spend_per_customer"]].sort_values("Spend_per_customer"))
rev_ch = tx.groupby("Acquisition_Channel").Revenue.sum(); mk["Revenue_from_channel"] = rev_ch; mk["Revenue_per_spend"] = mk.Revenue_from_channel / mk.Spend
print("\nRevenue earned per rupee of marketing spend:"); print(mk[["Spend", "Revenue_from_channel", "Revenue_per_spend"]].sort_values("Revenue_per_spend", ascending=False))

print("\n=== 8. OUTLIERS (IQR rule: below Q1-1.5*IQR or above Q3+1.5*IQR) ===")
def iqr(s, name):
    q1, q3 = s.quantile([.25, .75]); i = q3 - q1; lo, hi = q1 - 1.5 * i, q3 + 1.5 * i; o = s[(s < lo) | (s > hi)]
    print(f"{name}: Q1={q1:,.1f} Q3={q3:,.1f} IQR={i:,.1f} fences=({lo:,.1f}, {hi:,.1f}) -> {len(o)} outliers ({len(o) / len(s) * 100:.1f}%), max={s.max():,.1f}")
    return o
o = iqr(tr.Revenue, "Transaction Revenue")
print("   outlier rows by product:", tr.loc[o.index].Product.value_counts().to_dict(), "| by quantity:", tr.loc[o.index].Quantity.value_counts().to_dict())
for p in ["Starter", "Pro", "Enterprise"]: iqr(tr[tr.Product == p].Revenue, f"  Revenue within {p}")
iqr(act.Session_Minutes, "Session_Minutes"); iqr(act.Login_Count, "Login_Count"); iqr(mkt.Campaign_Spend, "Campaign_Spend"); iqr(mkt.Impressions, "Impressions")
iqr(pc.Revenue[pc.Revenue > 0], "Revenue per buying customer"); iqr(pc.Sessions, "Sessions per customer")
top = pc.sort_values("Revenue", ascending=False).head(5)[["Customer_ID", "Region", "Acquisition_Channel", "Transactions", "Revenue"]]; print("\nTop 5 customers by revenue:"); print(top)
print(f"Top 10% of buying customers give {pc.sort_values('Revenue', ascending=False).head(int(len(pc[pc.Revenue>0]) * .1)).Revenue.sum() / TR * 100:.1f}% of revenue")
print("Revenue per buying customer: mean", round(pc.Revenue[pc.Revenue > 0].mean(), 2), "median", pc.Revenue[pc.Revenue > 0].median())
print("Transactions per buying customer:", pc.Transactions[pc.Transactions > 0].describe().round(2).to_dict())

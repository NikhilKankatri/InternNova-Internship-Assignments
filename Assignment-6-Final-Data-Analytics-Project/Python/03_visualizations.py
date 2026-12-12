# Task 5: Data Visualization (10 charts)
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda f: os.path.join(BASE, "data", f)
FIG = os.path.join(BASE, "figures"); os.makedirs(FIG, exist_ok=True)
cust = pd.read_csv(D("customers_clean.csv"), parse_dates=["Signup_Date"]); tr = pd.read_csv(D("transactions_clean.csv"), parse_dates=["Transaction_Date"])
act = pd.read_csv(D("user_activity_clean.csv")); mkt = pd.read_csv(D("marketing_campaigns_clean.csv")); pc = pd.read_csv(D("customer_level_analysis.csv"))
tx = tr.merge(cust, on="Customer_ID"); TR = tr.Revenue.sum()
BLUE, TEAL, ORANGE, GREY = "#2E86C1", "#17A589", "#E67E22", "#95A5A6"
sns.set_theme(style="whitegrid", rc={"axes.spines.top": False, "axes.spines.right": False, "font.size": 11})
def save(name): plt.tight_layout(); plt.savefig(os.path.join(FIG, name), dpi=150, bbox_inches="tight"); plt.close(); print("saved", name)

prod = tr.groupby("Product").agg(T=("Revenue", "size"), R=("Revenue", "sum")).loc[["Starter", "Pro", "Enterprise"]]
x = np.arange(3); w = 0.38
fig, ax = plt.subplots(figsize=(8, 5))
b1 = ax.bar(x - w / 2, prod["T"] / prod["T"].sum() * 100, w, color=GREY, label="Share of transactions")
b2 = ax.bar(x + w / 2, prod.R / TR * 100, w, color=BLUE, label="Share of revenue")
for b in list(b1) + list(b2): ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.1f}%", ha="center", fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(prod.index); ax.set_ylabel("Share (%)"); ax.set_ylim(0, 58); ax.legend(frameon=False)
ax.set_title("Enterprise: 15% of transactions but 39% of revenue", fontweight="bold"); save("01_product_revenue_vs_transactions.png")

tr["Month"] = tr.Transaction_Date.dt.to_period("M").astype(str); mon = tr.groupby("Month").Revenue.sum()
labels = pd.to_datetime(mon.index).strftime("%b")
fig, ax = plt.subplots(figsize=(9, 5)); ax.plot(labels, mon.values / 1000, marker="o", color=TEAL, lw=2.5)
for l, v in zip(labels, mon.values / 1000): ax.annotate(f"{v:,.0f}K", (l, v), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=10)
ax.set_ylabel("Revenue (thousand Rs)"); ax.set_ylim(0, 1200); ax.set_title("Monthly revenue, January to August 2026", fontweight="bold"); save("02_monthly_revenue_trend.png")

ps = tr.groupby("Payment_Status").Revenue.sum().loc[["Paid", "Cancelled", "Refunded"]]
fig, ax = plt.subplots(figsize=(6.5, 5.5))
ax.pie(ps, labels=None, colors=[TEAL, ORANGE, "#7D3C98"], startangle=90, counterclock=False, wedgeprops=dict(width=0.38, edgecolor="white"))
ax.legend([f"{k}  {v / TR * 100:.2f}%" for k, v in ps.items()], loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False)
ax.text(0, 0, f"Rs {TR / 1e6:.2f}M\ntotal", ha="center", va="center", fontsize=13, fontweight="bold")
ax.set_title("Revenue by payment status", fontweight="bold"); save("03_payment_status_donut.png")

cust["Bought"] = cust.Customer_ID.isin(tr.Customer_ID); ch = cust[cust.Acquisition_Channel != "Unknown"].groupby("Acquisition_Channel").agg(C=("Customer_ID", "size"), B=("Bought", "mean")).sort_values("C", ascending=False)
fig, ax = plt.subplots(figsize=(8.5, 5)); bars = ax.bar(ch.index, ch.C, color=BLUE)
for b, r in zip(bars, ch.B): ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 4, f"{int(b.get_height())}\n({r * 100:.0f}% bought)", ha="center", fontsize=10)
ax.set_ylabel("Customers"); ax.set_ylim(0, 340); ax.set_title("Customers by acquisition channel (and share who bought)", fontweight="bold"); save("04_customers_by_channel.png")

mk = mkt.groupby("Channel").agg(S=("Campaign_Spend", "sum"), G=("Signups", "sum")); mk["cps"] = mk.S / mk.G; mk = mk.sort_values("cps")
fig, ax = plt.subplots(figsize=(8.5, 4.8)); bars = ax.barh(mk.index, mk.cps, color=[TEAL, TEAL, BLUE, BLUE, ORANGE]); ax.invert_yaxis()
for b, v in zip(bars, mk.cps): ax.text(v + 0.4, b.get_y() + b.get_height() / 2, f"Rs {v:.2f}", va="center")
ax.set_xlabel("Campaign spend per signup (Rs)"); ax.set_xlim(0, 29); ax.set_title("Cost per signup by marketing channel", fontweight="bold"); save("05_cost_per_signup.png")

rv = tx.groupby("Acquisition_Channel").Revenue.sum(); rr = (rv / mkt.groupby("Channel").Campaign_Spend.sum()).dropna().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(8.5, 4.8)); bars = ax.bar(rr.index, rr.values, color=[TEAL, BLUE, BLUE, BLUE, ORANGE])
for b, v in zip(bars, rr.values): ax.text(b.get_x() + b.get_width() / 2, v + 0.2, f"Rs {v:.2f}", ha="center")
ax.set_ylabel("Revenue per Rs 1 of campaign spend"); ax.set_ylim(0, 14.5); ax.set_title("Revenue earned for every rupee of marketing spend", fontweight="bold"); save("06_revenue_per_spend.png")

rg = tx.groupby("Region").Revenue.sum().sort_values(); fig, ax = plt.subplots(figsize=(8.5, 4.8)); bars = ax.barh(rg.index, rg.values / 1000, color=BLUE)
for b, v in zip(bars, rg.values): ax.text(v / 1000 + 15, b.get_y() + b.get_height() / 2, f"{v / 1000:,.0f}K  ({v / TR * 100:.1f}%)", va="center")
ax.set_xlabel("Revenue (thousand Rs)"); ax.set_xlim(0, 1550); ax.set_title("Revenue by customer region", fontweight="bold"); save("07_revenue_by_region.png")

fig, axs = plt.subplots(1, 2, figsize=(13, 5.2))
sns.heatmap(tr[["Quantity", "Unit_Price", "Discount", "Revenue"]].corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=axs[0], cbar=False); axs[0].set_title("Transaction level", fontweight="bold"); axs[0].tick_params(axis="y", rotation=0); axs[0].tick_params(axis="x", rotation=30)
sns.heatmap(pc[["Transactions", "Revenue", "Logins", "Avg_Session", "Sessions"]].corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=axs[1]); axs[1].set_title("Customer level (1,000 customers)", fontweight="bold"); axs[1].tick_params(axis="y", rotation=0); axs[1].tick_params(axis="x", rotation=30)
fig.suptitle("Correlation analysis", fontweight="bold", fontsize=13); save("08_correlation_heatmaps.png")

fig, ax = plt.subplots(figsize=(8.5, 5)); sns.boxplot(data=tr, x="Product", y="Revenue", order=["Starter", "Pro", "Enterprise"], palette=[GREY, BLUE, TEAL], hue="Product", legend=False, ax=ax, flierprops=dict(markerfacecolor=ORANGE, markersize=4))
ax.axhline(4663, ls="--", color=ORANGE, lw=1.2); ax.text(-0.45, 4800, "IQR fence for all transactions (Rs 4,663): only Enterprise reaches it", color=ORANGE, fontsize=10)
ax.set_ylabel("Revenue per transaction (Rs)"); ax.set_title("Revenue per transaction by product", fontweight="bold"); save("09_revenue_boxplot_by_product.png")

fu = act.groupby("Feature_Used").Login_Count.sum().sort_values(ascending=False); fig, ax = plt.subplots(figsize=(8, 4.6)); bars = ax.bar(fu.index, fu.values, color=BLUE)
for b in bars: ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 25, f"{int(b.get_height()):,}", ha="center")
ax.set_ylim(0, 3200); ax.set_ylabel("Total logins"); ax.set_title("Feature usage by logins: almost evenly spread", fontweight="bold"); save("10_feature_usage.png")

"""Build the charts used in the README from the query results."""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 160, "savefig.dpi": 160, "font.size": 11,
    "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlepad": 14,
    "axes.labelsize": 11, "axes.labelcolor": "#444444",
    "xtick.color": "#444444", "ytick.color": "#444444",
    "figure.facecolor": "white",
})
NAVY, TEAL, ORANGE, GREY = "#1f3a5f", "#2a9d8f", "#e76f51", "#c9ced6"

m = pd.read_csv(ROOT / "results" / "02_monthly_revenue.csv", parse_dates=["month"])
fig, ax = plt.subplots(figsize=(10, 4.6))
colors = [GREY if d.year == 2009 else (NAVY if d.year == 2010 else TEAL) for d in m["month"]]
ax.bar(m["month"], m["revenue"] / 1000, width=24, color=colors)
ax.set_title("Monthly revenue, December 2009 to December 2011 (GBP thousands)")
ax.set_ylabel("Revenue (GBP thousands)")
ax.set_xticks(pd.date_range("2009-12-01", "2011-12-01", freq="3MS"))
ax.set_xticklabels([d.strftime("%b %y") for d in pd.date_range("2009-12-01", "2011-12-01", freq="3MS")])
ax.annotate("Dec 2011\npartial\n(9 days)", xy=(m["month"].iloc[-1], m["revenue"].iloc[-1] / 1000),
            xytext=(6, 34), textcoords="offset points", fontsize=8.5, color="#666666",
            ha="left", va="bottom",
            arrowprops=dict(arrowstyle="-", color="#999999", lw=0.7))
ax.set_ylim(0, m["revenue"].max() / 1000 * 1.18)
fig.tight_layout()
fig.savefig(OUT / "01_monthly_revenue.png")
plt.close(fig)

c = pd.read_csv(ROOT / "results" / "03_customer_concentration.csv")
fig, ax = plt.subplots(figsize=(8.5, 4.8))
ax.plot(c["pct_group"], c["cumulative_pct_of_revenue"], color=NAVY, lw=2.4)
ax.fill_between(c["pct_group"], c["cumulative_pct_of_revenue"], color=NAVY, alpha=0.08)
for pct in (1, 5, 10, 20):
    y = c.loc[c["pct_group"] == pct, "cumulative_pct_of_revenue"].iloc[0]
    ax.plot([pct, pct], [0, y], color=ORANGE, lw=1, ls="--")
    ax.plot([0, pct], [y, y], color=ORANGE, lw=1, ls="--")
    ax.scatter([pct], [y], color=ORANGE, zorder=5, s=28)
    ax.annotate(f"top {pct}% = {y:.0f}% of revenue", xy=(pct, y), xytext=(14, -18 if pct == 1 else -12),
                textcoords="offset points", fontsize=9, color="#333333")
ax.set_xlim(0, 100); ax.set_ylim(0, 101)
ax.set_title("Revenue concentration: share of revenue by customer percentile")
ax.set_xlabel("Customers, ranked by revenue (percentile, richest first)")
ax.set_ylabel("Cumulative share of revenue (%)")
fig.tight_layout()
fig.savefig(OUT / "02_revenue_concentration.png")
plt.close(fig)

r = pd.read_csv(ROOT / "results" / "05_cohort_retention.csv", parse_dates=["cohort_month"])
pivot = r.pivot(index="cohort_month", columns="month_number", values="retention_pct")
pivot = pivot.loc[pivot.index >= "2010-01-01", :11]
fig, ax = plt.subplots(figsize=(10, 6))
im = ax.imshow(pivot.values, aspect="auto", cmap="Blues", vmin=0, vmax=100)
ax.set_xticks(range(pivot.shape[1]))
ax.set_xticklabels([f"M{i}" for i in pivot.columns])
ax.set_yticks(range(pivot.shape[0]))
ax.set_yticklabels([d.strftime("%b %Y") for d in pivot.index], fontsize=8.5)
for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]):
        v = pivot.values[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5,
                    color="white" if v > 55 else "#333333")
ax.set_title("Cohort retention: % of each month's new customers buying again")
ax.set_xlabel("Months after first purchase")
ax.set_ylabel("Cohort (month of first purchase)")
fig.colorbar(im, ax=ax, shrink=0.75, label="% of cohort still buying")
fig.tight_layout()
fig.savefig(OUT / "03_cohort_retention.png")
plt.close(fig)

b = pd.read_csv(ROOT / "results" / "04_repeat_vs_onetime.csv")
one_key = b[b.buyer_type == "1 order"].iloc[0]
rep_key = b[b.buyer_type != "1 order"].iloc[0]
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = ["Customers", "Revenue"]
one = [one_key.pct_of_customers, one_key.pct_of_revenue]
rep = [rep_key.pct_of_customers, rep_key.pct_of_revenue]
y = np.arange(len(labels))
ax.barh(y, one, color=ORANGE, label="Bought once")
ax.barh(y, rep, left=one, color=NAVY, label="Bought 2+ times")
for i in range(2):
    if one[i] > 8:
        ax.text(one[i] / 2, i, f"{one[i]:.1f}%", ha="center", va="center", color="white", fontsize=10)
    else:
        ax.text(one[i] + 1.5, i + 0.44, f"{one[i]:.1f}% bought once", ha="left", va="bottom",
                color="#a8432a", fontsize=9.5, fontweight="bold")
    ax.text(one[i] + rep[i] / 2, i, f"{rep[i]:.1f}%", ha="center", va="center", color="white", fontsize=10)
ax.set_yticks(y); ax.set_yticklabels(labels)
ax.set_xlim(0, 100); ax.set_xlabel("Share of total (%)")
ax.set_title("One-time vs repeat buyers: customers and revenue")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.45), ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(OUT / "04_repeat_vs_onetime.png")
plt.close(fig)

d = pd.read_csv(ROOT / "results" / "06_revenue_at_risk.csv")
order = ["active (0-90 days)", "slipping (91-180 days)", "dormant (180+ days)"]
d["status"] = pd.Categorical(d["status"], categories=order, ordered=True)
d = d.sort_values("status")
fig, ax = plt.subplots(figsize=(9.5, 4.2))
cols = [TEAL, "#e9c46a", ORANGE]
bars = ax.bar(d["status"], d["spend_in_last_year_of_buying"] / 1000, color=cols, width=0.55)
for bar, (_, row) in zip(bars, d.iterrows()):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 90,
            f"GBP {row.spend_in_last_year_of_buying/1000:,.0f}k\n{int(row.customers)} customers",
            ha="center", va="bottom", fontsize=9.5, color="#333333")
ax.set_title("Top 20% of customers by revenue: spend in their last year of buying")
ax.set_ylabel("GBP thousands")
ax.set_ylim(0, d["spend_in_last_year_of_buying"].max() / 1000 * 1.28)
fig.tight_layout()
fig.savefig(OUT / "05_dormant_customers.png")
plt.close(fig)
print("charts written")

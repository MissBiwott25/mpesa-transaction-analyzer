"""
Mobile Money Transaction Analyzer
===================================
A Python data analysis tool for understanding personal finance patterns
from M-PESA-style mobile money transaction data.

Author: Stacy Jemtai
GitHub: github.com/stacyjemtai
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

# ── Configuration ─────────────────────────────────────────────────────────────
DATA_FILE = "transactions.csv"
OUTPUT_DIR = "outputs"
ANOMALY_THRESHOLD = 2.5  # Z-score threshold for flagging anomalies

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ── 1. Load & Clean Data ──────────────────────────────────────────────────────
def load_and_clean(filepath):
    """Load transaction CSV and perform basic cleaning."""
    df = pd.read_csv(filepath, parse_dates=["date"])

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Drop incomplete rows
    initial_count = len(df)
    df.dropna(subset=["transaction_id", "amount_kes", "type"], inplace=True)
    dropped = initial_count - len(df)
    if dropped:
        print(f"⚠  Dropped {dropped} incomplete row(s).")

    # Remove duplicate transactions
    df.drop_duplicates(subset="transaction_id", inplace=True)

    # Keep only completed transactions
    df = df[df["status"] == "completed"].copy()

    # Add useful time columns
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["day_of_week"] = df["date"].dt.day_name()
    df["week"] = df["date"].dt.isocalendar().week

    print(f"✅  Loaded {len(df)} valid transactions from {filepath}\n")
    return df


# ── 2. Summary Statistics ─────────────────────────────────────────────────────
def summary_statistics(df):
    """Print high-level financial summary."""
    income = df[df["type"] == "receive_money"]["amount_kes"].sum()
    expenses = df[df["type"].isin(["send_money", "paybill", "withdraw"])]["amount_kes"].sum()
    net = income - expenses

    print("=" * 50)
    print("       FINANCIAL SUMMARY (KES)")
    print("=" * 50)
    print(f"  Total Income     : KES {income:>12,.0f}")
    print(f"  Total Expenses   : KES {expenses:>12,.0f}")
    print(f"  Net Balance      : KES {net:>12,.0f}")
    print(f"  Transactions     : {len(df)}")
    print(f"  Date Range       : {df['date'].min().date()} → {df['date'].max().date()}")
    print("=" * 50)
    print()
    return income, expenses, net


# ── 3. Spending by Category ───────────────────────────────────────────────────
def spending_by_category(df):
    """Analyse and visualise spending broken down by category."""
    spend_df = df[df["type"].isin(["send_money", "paybill"])].copy()
    category_totals = (
        spend_df.groupby("category")["amount_kes"]
        .sum()
        .sort_values(ascending=False)
    )

    print("📊  Spending by Category:")
    for cat, total in category_totals.items():
        print(f"     {cat:<25} KES {total:>10,.0f}")
    print()

    # Plot
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = plt.cm.Blues_r([i / len(category_totals) for i in range(len(category_totals))])
    bars = ax.barh(category_totals.index, category_totals.values, color=colors, edgecolor="white")
    ax.set_xlabel("Total Spent (KES)", fontsize=11)
    ax.set_title("Spending by Category", fontsize=14, fontweight="bold", pad=15)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.bar_label(bars, fmt="KES {:,.0f}".format, padding=4, fontsize=8)
    ax.invert_yaxis()
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "spending_by_category.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  → Chart saved: {path}\n")
    return category_totals


# ── 4. Monthly Cash Flow ──────────────────────────────────────────────────────
def monthly_cashflow(df):
    """Compare income vs expenses per month."""
    income_m = (
        df[df["type"] == "receive_money"]
        .groupby("month")["amount_kes"].sum()
    )
    expense_m = (
        df[df["type"].isin(["send_money", "paybill", "withdraw"])]
        .groupby("month")["amount_kes"].sum()
    )
    cashflow = pd.DataFrame({"Income": income_m, "Expenses": expense_m}).fillna(0)
    cashflow["Net"] = cashflow["Income"] - cashflow["Expenses"]

    print("📅  Monthly Cash Flow:")
    print(cashflow.to_string())
    print()

    # Plot
    fig, ax = plt.subplots(figsize=(9, 5))
    x = range(len(cashflow))
    width = 0.3
    ax.bar([i - width / 2 for i in x], cashflow["Income"], width, label="Income", color="#2ECC71", alpha=0.85)
    ax.bar([i + width / 2 for i in x], cashflow["Expenses"], width, label="Expenses", color="#E74C3C", alpha=0.85)
    ax.plot(x, cashflow["Net"], marker="o", color="#2C3E50", linewidth=2, label="Net", zorder=5)
    ax.set_xticks(list(x))
    ax.set_xticklabels(cashflow.index, rotation=15)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_title("Monthly Cash Flow (KES)", fontsize=14, fontweight="bold", pad=15)
    ax.set_ylabel("Amount (KES)")
    ax.legend()
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "monthly_cashflow.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"  → Chart saved: {path}\n")
    return cashflow


# ── 5. Anomaly Detection ──────────────────────────────────────────────────────
def detect_anomalies(df):
    """Flag transactions with unusually high amounts using Z-score."""
    spend_df = df[df["type"].isin(["send_money", "paybill", "withdraw"])].copy()
    mean = spend_df["amount_kes"].mean()
    std = spend_df["amount_kes"].std()
    spend_df["z_score"] = (spend_df["amount_kes"] - mean) / std
    anomalies = spend_df[spend_df["z_score"].abs() > ANOMALY_THRESHOLD]

    print(f"🚨  Anomaly Detection (Z-score > {ANOMALY_THRESHOLD}):")
    if anomalies.empty:
        print("     No anomalies detected.\n")
    else:
        for _, row in anomalies.iterrows():
            print(
                f"     [{row['transaction_id']}] {row['date'].date()} | "
                f"{row['type']} | KES {row['amount_kes']:,.0f} | "
                f"{row['counterparty']} | Z={row['z_score']:.2f}"
            )
        print()
    return anomalies


# ── 6. Top Counterparties ─────────────────────────────────────────────────────
def top_counterparties(df, n=5):
    """Show the top recipients of outgoing money."""
    out_df = df[df["type"].isin(["send_money", "paybill"])]
    top = (
        out_df.groupby("counterparty")["amount_kes"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
    )
    print(f"🏆  Top {n} Payment Recipients:")
    for party, total in top.items():
        print(f"     {party:<30} KES {total:>10,.0f}")
    print()
    return top


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("\n🔍  Mobile Money Transaction Analyzer")
    print("    Stacy Jemtai | github.com/stacyjemtai\n")

    df = load_and_clean(DATA_FILE)
    summary_statistics(df)
    spending_by_category(df)
    monthly_cashflow(df)
    detect_anomalies(df)
    top_counterparties(df)

    print("✅  Analysis complete. Charts saved to /outputs")


if __name__ == "__main__":
    main()

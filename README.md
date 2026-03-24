# 📱 Mobile Money Transaction Analyzer

A Python data analysis tool that processes M-PESA-style mobile money transaction data to uncover personal finance patterns, visualise spending behaviour, and flag anomalous transactions.

Built as a portfolio project to demonstrate practical data analysis skills using Python — with a focus on financial data relevant to the East African fintech context.

---

## 🎯 What This Project Does

| Feature | Description |
|---|---|
| **Data Cleaning** | Loads and validates raw transaction CSVs, handles missing values and duplicates |
| **Financial Summary** | Computes total income, expenses, and net balance across a date range |
| **Spending Breakdown** | Categorises outgoing transactions and visualises them with horizontal bar charts |
| **Monthly Cash Flow** | Compares income vs. expenses month-over-month with trend line |
| **Anomaly Detection** | Flags statistically unusual transactions using Z-score analysis |
| **Top Recipients** | Identifies the counterparties receiving the most money |

---

## 🛠️ Tech Stack

- **Python 3.10+**
- **pandas** — data loading, cleaning, grouping, and aggregation
- **matplotlib** — data visualisation and chart export

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/stacyjemtai/mpesa-transaction-analyzer.git
cd mpesa-transaction-analyzer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Add your transaction data
Replace `transactions.csv` with your own M-PESA export, or use the included sample dataset.

Your CSV should have these columns:
```
transaction_id, date, type, amount_kes, category, counterparty, status
```

### 4. Run the analysis
```bash
python analyze.py
```

Charts are saved automatically to the `/outputs` folder.

---

## 📊 Sample Output

```
🔍  Mobile Money Transaction Analyzer

✅  Loaded 60 valid transactions from transactions.csv

==================================================
       FINANCIAL SUMMARY (KES)
==================================================
  Total Income     : KES      192,500
  Total Expenses   : KES      253,450
  Net Balance      : KES      -60,950
  Transactions     : 60
  Date Range       : 2024-01-03 → 2024-04-28
==================================================

📊  Spending by Category:
     Food & Groceries          KES     42,900
     Rent                      KES     60,000
     ...

🚨  Anomaly Detection (Z-score > 2.5):
     [TXN046] 2024-04-01 | send_money | KES 99,500 | Unknown Vendor | Z=8.94
```

---

## 💡 Key Insights from Sample Data

- **Rent** is the single largest expense category at KES 60,000 over 4 months
- **Food & Groceries** shows a gradual upward trend month-over-month
- **One anomalous transaction** was flagged in April (KES 99,500 to an unknown vendor) — a potential fraud indicator
- **Freelance income** is growing, supplementing a fixed salary

---

## 🌍 Why This Matters

Mobile money is the financial backbone for millions of people across Sub-Saharan Africa. Tools that help individuals and organisations understand their transaction data — detect fraud, track spending, and plan better — have direct, real-world development impact.

This project is a small but practical step in that direction.

---

## 🔮 Future Improvements

- [ ] Add a savings rate calculator
- [ ] Build a simple CLI interface with `argparse`
- [ ] Export summary report as PDF
- [ ] Support Airtel Money and Equitel CSV formats
- [ ] Add ML-based anomaly detection with `scikit-learn`

---

## 👩‍💻 Author

**Stacy Jemtai**  
B.Tech Information Technology | ALX Software Engineering  
📍 Nairobi, Kenya  
✉️ stacyjemtai@gmail.com

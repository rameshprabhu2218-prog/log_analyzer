# 📋 Server Log Analyzer Pipeline

Parses raw server access logs, extracts structured data, loads it into SQLite, and produces an analytics report — a classic Data Engineering task.

## 📌 What This Project Does
- **Generates** realistic fake server log entries
- **Parses** raw log lines using regex into structured fields
- **Loads** parsed data into SQLite
- **Analyses** traffic: top endpoints, error rates, peak hours, status code breakdown

## 🛠️ Tech Stack
- Python 3.x
- Pandas
- SQLite3
- Regular Expressions (re)
- Collections

## 📁 Project Structure
```
project3_log_analyzer/
│
├── logs/
│   └── access.log           # Sample server logs (auto-generated)
├── generate_logs.py         # Generates fake access logs
├── log_analyzer.py          # Parse → Load → Analyse pipeline
├── requirements.txt
└── README.md
```

## ▶️ How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Generate sample log file
python generate_logs.py

# Run the analysis pipeline
python log_analyzer.py
```

## 📊 Sample Output
```
==========================================
        SERVER LOG ANALYTICS REPORT
==========================================
  Total Requests   : 1,000
  Unique IPs       : 245
  Error Rate       : 8.30%
  Top Endpoint     : /api/products (312 hits)

  Status Code Breakdown:
    200 OK          → 845
    404 Not Found   → 63
    500 Server Err  → 20
==========================================
```

## 💡 Key Concepts Demonstrated
- Regex-based log parsing
- Unstructured → structured data transformation
- Batch data loading into SQL
- Aggregation & analytics queries
- Real-world data engineering workflow

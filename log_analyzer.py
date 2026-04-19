"""
log_analyzer.py
Parses raw server access logs → SQLite → analytics report.
Pipeline: Extract (read log) → Transform (regex parse) → Load (SQLite) → Analyse (SQL queries)
"""

import re
import sqlite3
import logging
import os
import pandas as pd
from datetime import datetime
from collections import Counter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

LOG_FILE = "logs/access.log"
DB_FILE  = "logs.db"
TABLE    = "access_logs"

# Apache Combined Log Format regex
LOG_PATTERN = re.compile(
    r'(?P<ip>\d+\.\d+\.\d+\.\d+)'          # IP address
    r' - - \['
    r'(?P<timestamp>[^\]]+)'                # timestamp
    r'\] "'
    r'(?P<method>\w+) '                     # HTTP method
    r'(?P<endpoint>\S+) '                   # endpoint
    r'HTTP/[\d.]+"'                         # protocol
    r' (?P<status>\d{3})'                   # status code
    r' (?P<size>\d+)'                       # response size
    r'.*?"(?P<user_agent>[^"]*)"'           # user agent
)


# ── EXTRACT ───────────────────────────────────────────────────────────────────
def extract(filepath: str) -> list:
    log.info(f"[EXTRACT] Reading log file: {filepath}")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"{filepath} not found. Run generate_logs.py first.")
    with open(filepath, "r") as f:
        lines = f.readlines()
    log.info(f"[EXTRACT] Read {len(lines)} log lines.")
    return lines


# ── TRANSFORM ─────────────────────────────────────────────────────────────────
def transform(lines: list) -> pd.DataFrame:
    log.info("[TRANSFORM] Parsing log lines with regex ...")
    records = []
    failed  = 0

    for line in lines:
        m = LOG_PATTERN.search(line.strip())
        if m:
            d = m.groupdict()
            try:
                d["timestamp"] = datetime.strptime(d["timestamp"], "%d/%b/%Y:%H:%M:%S %z").isoformat()
            except ValueError:
                d["timestamp"] = None
            d["status"] = int(d["status"])
            d["size"]   = int(d["size"])
            records.append(d)
        else:
            failed += 1

    log.info(f"[TRANSFORM] Parsed {len(records)} records | {failed} lines skipped (bad format)")
    df = pd.DataFrame(records)

    # Derive useful columns
    df["hour"]         = pd.to_datetime(df["timestamp"], errors="coerce").dt.hour
    df["date"]         = pd.to_datetime(df["timestamp"], errors="coerce").dt.date.astype(str)
    df["is_error"]     = df["status"] >= 400
    df["status_class"] = (df["status"] // 100).astype(str) + "xx"

    return df


# ── LOAD ──────────────────────────────────────────────────────────────────────
def load(df: pd.DataFrame, db_path: str, table: str) -> None:
    log.info(f"[LOAD] Writing {len(df)} records to {db_path}")
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table, conn, if_exists="replace", index=False)
    log.info("[LOAD] Done.")


# ── ANALYSE ───────────────────────────────────────────────────────────────────
def analyse(db_path: str, table: str) -> None:
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)

    total       = len(df)
    unique_ips  = df["ip"].nunique()
    error_rate  = df["is_error"].mean() * 100
    top_ep      = df["endpoint"].value_counts().idxmax()
    top_ep_cnt  = df["endpoint"].value_counts().max()
    peak_hour   = int(df["hour"].value_counts().idxmax())
    status_cnt  = df["status"].value_counts().sort_index()

    print("\n" + "="*50)
    print("      SERVER LOG ANALYTICS REPORT")
    print("="*50)
    print(f"  Total Requests   : {total:,}")
    print(f"  Unique IPs       : {unique_ips:,}")
    print(f"  Error Rate       : {error_rate:.2f}%")
    print(f"  Peak Hour        : {peak_hour:02d}:00")
    print(f"  Top Endpoint     : {top_ep} ({top_ep_cnt} hits)")

    print("\n  Status Code Breakdown:")
    status_labels = {200:"OK", 301:"Moved", 302:"Found",
                     400:"Bad Req", 404:"Not Found", 500:"Server Err", 503:"Unavail"}
    for code, count in status_cnt.items():
        label = status_labels.get(int(code), "")
        bar   = "█" * (count * 20 // total)
        print(f"    {code} {label:<12} {count:>5}  {bar}")

    print("\n  Top 5 Endpoints:")
    for ep, cnt in df["endpoint"].value_counts().head(5).items():
        print(f"    {ep:<30} {cnt:>5} requests")

    print("\n  Requests by Hour (top 5):")
    for hour, cnt in df["hour"].value_counts().head(5).items():
        print(f"    {int(hour):02d}:00   {cnt} requests")

    print("="*50 + "\n")


# ── MAIN ──────────────────────────────────────────────────────────────────────
def run():
    log.info("===== LOG ANALYZER PIPELINE STARTED =====")
    lines = extract(LOG_FILE)
    df    = transform(lines)
    load(df, DB_FILE, TABLE)
    analyse(DB_FILE, TABLE)
    log.info("===== LOG ANALYZER PIPELINE COMPLETE ✅ =====")


if __name__ == "__main__":
    run()

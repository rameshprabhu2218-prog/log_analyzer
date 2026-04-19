"""
generate_logs.py
Creates a realistic fake Apache-style access.log for the analyzer demo.
"""

import random
import os
from datetime import datetime, timedelta

random.seed(99)

ENDPOINTS = [
    "/", "/api/products", "/api/users", "/api/orders",
    "/login", "/logout", "/dashboard", "/about",
    "/api/cart", "/api/checkout", "/static/main.css",
    "/favicon.ico", "/api/unknown-route",
]

METHODS  = ["GET", "POST", "PUT", "DELETE"]
STATUS   = [200, 200, 200, 200, 200, 301, 302, 400, 404, 404, 500, 503]
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
    "curl/7.68.0",
    "python-requests/2.28.0",
    "Mozilla/5.0 (Linux; Android 11)",
]

def random_ip():
    return f"{random.randint(10,220)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"

def generate_logs(n: int = 1000, filepath: str = "logs/access.log"):
    os.makedirs("logs", exist_ok=True)
    start = datetime(2024, 6, 1, 0, 0, 0)
    lines = []

    for _ in range(n):
        ts       = start + timedelta(seconds=random.randint(0, 30 * 24 * 3600))
        ip       = random_ip()
        method   = random.choice(METHODS)
        endpoint = random.choice(ENDPOINTS)
        status   = random.choice(STATUS)
        size     = random.randint(200, 50000)
        agent    = random.choice(USER_AGENTS)
        ts_str   = ts.strftime("%d/%b/%Y:%H:%M:%S +0000")

        line = f'{ip} - - [{ts_str}] "{method} {endpoint} HTTP/1.1" {status} {size} "-" "{agent}"'
        lines.append(line)

    with open(filepath, "w") as f:
        f.write("\n".join(lines))

    print(f"✅ Generated {n} log entries → {filepath}")

if __name__ == "__main__":
    generate_logs()

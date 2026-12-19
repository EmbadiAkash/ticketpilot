"""Sends repeated tickets to a running server and prints metrics. Use it for your 'Operational Evidence'.
Run once with CACHE_ENABLED=false (before) and once with true (after); screenshot both outputs."""
import sys, httpx
base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
tickets = ["I was charged twice, refund ASAP", "App crashes with timeout error", "I forgot my password", "Where is your office?"]
with httpx.Client(timeout=60) as c:
    for i in range(40):
        c.post(f"{base}/triage", json={"text": tickets[i % len(tickets)]})
    print(c.get(f"{base}/metrics").json())

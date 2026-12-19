"""TicketPilot: a 3-agent support-ticket triage service with built-in operations telemetry."""
import os, time, hashlib, logging, json
from collections import defaultdict
from fastapi import FastAPI
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("ticketpilot")

app = FastAPI(title="TicketPilot", version="1.0.0")

USE_LLM = bool(os.getenv("ANTHROPIC_API_KEY"))          # real LLM if key is set, else rule-based fallback
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true") == "true"
MODEL = os.getenv("MODEL", "claude-sonnet-4-5")
PRICE_PER_1K_TOKENS = 0.003                              # rough estimate used for the cost metric

CACHE: dict = {}
STATS: dict = defaultdict(float)                         # counters for /metrics


class Ticket(BaseModel):
    text: str


def llm(prompt: str) -> str:
    """Single place where the LLM is called, so cost and latency are tracked in one spot."""
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(model=MODEL, max_tokens=200,
                                 messages=[{"role": "user", "content": prompt}])
    STATS["llm_calls"] += 1
    STATS["est_cost_usd"] += (len(prompt) / 4 + 200) / 1000 * PRICE_PER_1K_TOKENS
    return msg.content[0].text.strip()


# ---------- Agent 1: Classifier ----------
KEYWORDS = {
    "billing": ["refund", "charge", "invoice", "payment", "billed"],
    "technical": ["error", "crash", "bug", "not working", "timeout", "down"],
    "account": ["password", "login", "locked", "account", "email change"],
}

def classifier_agent(text: str) -> str:
    if USE_LLM:
        out = llm(f"Classify this support ticket as billing, technical, account or general. "
                  f"Reply with one word.\n\n{text}").lower()
        return out if out in {"billing", "technical", "account", "general"} else "general"
    t = text.lower()
    scores = {c: sum(k in t for k in ks) for c, ks in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


# ---------- Agent 2: Prioritizer ----------
URGENT = ["urgent", "asap", "immediately", "down", "outage", "cannot access", "charged twice"]

def prioritizer_agent(text: str, category: str) -> str:
    t = text.lower()
    if any(k in t for k in URGENT):
        return "P1"
    return "P2" if category in ("billing", "technical") else "P3"


# ---------- Agent 3: Responder ----------
TEMPLATES = {
    "billing": "Thanks for reaching out. We are reviewing your billing concern and will update you shortly.",
    "technical": "Sorry about the trouble. Our engineers are investigating; please share any error message.",
    "account": "We can help with your account. Please verify your registered email so we can proceed.",
    "general": "Thanks for contacting us. A support agent will reply soon.",
}

def responder_agent(text: str, category: str, priority: str) -> str:
    if USE_LLM:
        return llm(f"Write a 2-sentence polite support reply. Category: {category}. "
                   f"Priority: {priority}. Ticket: {text}")
    return TEMPLATES[category]


# ---------- API ----------
@app.post("/triage")
def triage(ticket: Ticket):
    start = time.perf_counter()
    key = hashlib.sha256(ticket.text.strip().lower().encode()).hexdigest()
    STATS["requests"] += 1

    if CACHE_ENABLED and key in CACHE:                    # optimisation: skip all agents on repeat tickets
        STATS["cache_hits"] += 1
        result = CACHE[key]
    else:
        category = classifier_agent(ticket.text)
        priority = prioritizer_agent(ticket.text, category)
        reply = responder_agent(ticket.text, category, priority)
        result = {"category": category, "priority": priority, "reply": reply}
        if CACHE_ENABLED:
            CACHE[key] = result

    ms = (time.perf_counter() - start) * 1000
    STATS["total_latency_ms"] += ms
    log.info(json.dumps({"event": "triage", "latency_ms": round(ms, 2), **{k: result[k] for k in ("category", "priority")}}))
    return {**result, "latency_ms": round(ms, 2)}


@app.get("/health")
def health():
    return {"status": "ok", "mode": "llm" if USE_LLM else "rule-based"}


@app.get("/metrics")
def metrics():
    n = STATS["requests"] or 1
    return {
        "requests": int(STATS["requests"]),
        "cache_hits": int(STATS["cache_hits"]),
        "cache_hit_rate": round(STATS["cache_hits"] / n, 3),
        "avg_latency_ms": round(STATS["total_latency_ms"] / n, 2),
        "llm_calls": int(STATS["llm_calls"]),
        "est_cost_usd": round(STATS["est_cost_usd"], 5),
    }

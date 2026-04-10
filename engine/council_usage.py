#!/usr/bin/env python3
"""Council API usage tracking — per-model token consumption and cost estimation.

Tracks every council call across OpenAI, Gemini, DeepSeek, and Anthropic API.
Separate from usage.py which tracks Claude CLI (Max plan) sessions.

Storage: ~/.autoagent/council_usage.json
Format: {
    "2026-04-10": {
        "gpt-4o":            {"input_tokens": 1200, "output_tokens": 400, "calls": 3, "cost_usd": 0.007},
        "gemini-2.5-flash":  {"input_tokens": 800,  "output_tokens": 300, "calls": 2, "cost_usd": 0.0003},
        "deepseek-chat":     {"input_tokens": 600,  "output_tokens": 200, "calls": 1, "cost_usd": 0.0004},
        "claude-sonnet-4-6": {"input_tokens": 900,  "output_tokens": 350, "calls": 2, "cost_usd": 0.008},
    }
}

Monthly budget defaults (USD) — override via ~/.autoagent/spending_config.json:
    openai: 50, gemini: 20, deepseek: 10, anthropic: 30
"""
import json
import logging
from datetime import date, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)

# Per-model pricing in USD per 1M tokens
# Keys match what we record (model name from API call)
MODEL_PRICING: dict[str, dict[str, float]] = {
    "gpt-4o":             {"input": 2.50,  "output": 10.00},
    "gemini-2.5-flash":   {"input": 0.15,  "output": 0.60},
    "gemini-2.5-pro":     {"input": 1.25,  "output": 10.00},
    "gemini-flash-lite":  {"input": 0.075, "output": 0.30},
    "deepseek-chat":      {"input": 0.27,  "output": 1.10},
    "claude-sonnet-4-6":  {"input": 3.00,  "output": 15.00},
    "claude-opus-4-6":    {"input": 15.00, "output": 75.00},
    "claude-haiku-4-5":   {"input": 0.80,  "output": 4.00},
}

# Default monthly budgets per provider (USD)
DEFAULT_BUDGETS: dict[str, float] = {
    "openai":    50.0,
    "gemini":    20.0,
    "deepseek":  10.0,
    "anthropic": 30.0,
}

# Map model names to provider buckets
MODEL_PROVIDER: dict[str, str] = {
    "gpt-4o":             "openai",
    "gemini-2.5-flash":   "gemini",
    "gemini-2.5-pro":     "gemini",
    "gemini-flash-lite":  "gemini",
    "deepseek-chat":      "deepseek",
    "claude-sonnet-4-6":  "anthropic",
    "claude-opus-4-6":    "anthropic",
    "claude-haiku-4-5":   "anthropic",
}

_COUNCIL_USAGE_FILE = Path.home() / ".autoagent" / "council_usage.json"
_SPENDING_CONFIG_FILE = Path.home() / ".autoagent" / "spending_config.json"


def _load() -> dict:
    if not _COUNCIL_USAGE_FILE.exists():
        return {}
    try:
        return json.loads(_COUNCIL_USAGE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(data: dict):
    _COUNCIL_USAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    _COUNCIL_USAGE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate cost in USD given token counts and model pricing."""
    pricing = MODEL_PRICING.get(model)
    if not pricing:
        return 0.0
    cost = (input_tokens / 1_000_000) * pricing["input"]
    cost += (output_tokens / 1_000_000) * pricing["output"]
    return round(cost, 6)


def record_council_call(model: str, input_tokens: int, output_tokens: int, cost_usd: float = 0.0):
    """Record token usage from a single council API call.

    Args:
        model: Model name (e.g. 'gpt-4o', 'gemini-2.5-flash')
        input_tokens: Prompt/input token count
        output_tokens: Completion/output token count
        cost_usd: Actual cost if provided by API, else estimated from pricing table
    """
    if input_tokens == 0 and output_tokens == 0:
        return

    if cost_usd == 0.0:
        cost_usd = _estimate_cost(model, input_tokens, output_tokens)

    today = str(date.today())
    data = _load()

    if today not in data:
        data[today] = {}

    day = data[today]
    if model not in day:
        day[model] = {"input_tokens": 0, "output_tokens": 0, "calls": 0, "cost_usd": 0.0}

    entry = day[model]
    entry["input_tokens"] += input_tokens
    entry["output_tokens"] += output_tokens
    entry["calls"] += 1
    entry["cost_usd"] = round(entry["cost_usd"] + cost_usd, 6)

    _save(data)
    logger.debug(
        "[CouncilUsage] %s: %d in + %d out = est $%.5f",
        model, input_tokens, output_tokens, cost_usd,
    )


def get_budgets() -> dict[str, float]:
    """Load monthly budgets from spending_config.json, falling back to defaults."""
    if _SPENDING_CONFIG_FILE.exists():
        try:
            cfg = json.loads(_SPENDING_CONFIG_FILE.read_text(encoding="utf-8"))
            return {k: cfg.get(k, DEFAULT_BUDGETS[k]) for k in DEFAULT_BUDGETS}
        except Exception:
            pass
    return dict(DEFAULT_BUDGETS)


def get_spending(period: str = "week") -> dict:
    """Aggregate council spending by model for the given period.

    Args:
        period: 'today', 'week', or 'month' (last 30 days)

    Returns dict keyed by model name with: input_tokens, output_tokens, calls, cost_usd
    """
    data = _load()
    today = date.today()

    if period == "today":
        days = 1
    elif period == "week":
        days = 7
    else:  # month
        days = 30

    totals: dict[str, dict] = {}

    for i in range(days):
        day_str = str(today - timedelta(days=i))
        if day_str not in data:
            continue
        for model, entry in data[day_str].items():
            if model not in totals:
                totals[model] = {"input_tokens": 0, "output_tokens": 0, "calls": 0, "cost_usd": 0.0}
            t = totals[model]
            t["input_tokens"] += entry.get("input_tokens", 0)
            t["output_tokens"] += entry.get("output_tokens", 0)
            t["calls"] += entry.get("calls", 0)
            t["cost_usd"] = round(t["cost_usd"] + entry.get("cost_usd", 0.0), 6)

    return totals


def get_provider_spending(period: str = "month") -> dict[str, dict]:
    """Aggregate spending by provider bucket (openai/gemini/deepseek/anthropic).

    Returns dict: {provider: {cost_usd, calls, models: [...]}}
    """
    model_totals = get_spending(period)
    providers: dict[str, dict] = {}

    for model, totals in model_totals.items():
        provider = MODEL_PROVIDER.get(model, "other")
        if provider not in providers:
            providers[provider] = {"cost_usd": 0.0, "calls": 0, "models": []}
        p = providers[provider]
        p["cost_usd"] = round(p["cost_usd"] + totals["cost_usd"], 6)
        p["calls"] += totals["calls"]
        p["models"].append({"model": model, **totals})

    return providers

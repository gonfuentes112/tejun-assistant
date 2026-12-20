import csv
from datetime import datetime
from pathlib import Path

PRICE_IN = 0.10 / 1_000_000  # USD per input token, Haiku 5.5
PRICE_OUT = 0.50 / 1_000_000  # USD per output token
LIMIT_USD = 5.0
LOG = Path("cost_log.csv")


class BudgetExceeded(Exception):
    pass


def total_so_far() -> float:
    if not LOG.exists():
        return 0.0
    with LOG.open(encoding="utf-8") as f:
        return sum(float(row["cost_usd"]) for row in csv.DictReader(f))


def check_budget() -> None:
    if total_so_far() >= LIMIT_USD:
        raise BudgetExceeded


def record_usage(input_tokens: int, output_tokens: int) -> float:
    cost = input_tokens * PRICE_IN + output_tokens * PRICE_OUT
    is_new = not LOG.exists()
    with LOG.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new:
            writer.writerow(["time", "input_tokens", "output_tokens", "cost_usd"])
        writer.writerow(
            [
                datetime.now().isoformat(timespec="seconds"),
                input_tokens,
                output_tokens,
                f"{cost:.8f}",
            ]
        )
    return total_so_far()

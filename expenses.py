"""Team expenses: the logic behind a small internal expense tool."""

import json
from dataclasses import asdict, dataclass
from datetime import date as Date
from decimal import Decimal, InvalidOperation
from pathlib import Path

CATEGORIES = ("travel", "food", "software", "hardware", "other")
MAX_AMOUNT = Decimal("1000000")


@dataclass
class Expense:
    id: int
    date: str  # ISO date, yyyy-mm-dd
    person: str
    category: str
    amount_cents: int
    note: str = ""


def parse_amount(value) -> int:
    """Turn "12.50" or 12.5 into 1250 cents. Rejects zero, negatives, huge amounts and more than 2 decimals."""
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError(f"amount is not a number: {value!r}")
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be more than 0")
    if amount > MAX_AMOUNT:
        raise ValueError(f"amount must be at most {MAX_AMOUNT}")
    if amount.as_tuple().exponent < -2:
        raise ValueError("amount has more than 2 decimals")
    return int(amount * 100)


def totals_by_category(expenses) -> dict:
    totals = {category: 0 for category in CATEGORIES}
    for expense in expenses:
        totals[expense.category] += expense.amount_cents
    return totals


class Store:
    """Keeps expenses in one JSON file."""

    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> list:
        if not self.path.exists():
            return []
        return [Expense(**row) for row in json.loads(self.path.read_text())]

    def save(self, expenses) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([asdict(e) for e in expenses], indent=2))

    def add(self, date, person, category, amount, note="") -> Expense:
        Date.fromisoformat(date)  # raises ValueError on a bad date
        person = str(person).strip()
        if not person:
            raise ValueError("person is required")
        if category not in CATEGORIES:
            raise ValueError(f"category must be one of {', '.join(CATEGORIES)}")
        expenses = self.load()
        expense = Expense(
            id=max((e.id for e in expenses), default=0) + 1,
            date=date,
            person=person,
            category=category,
            amount_cents=parse_amount(amount),
            note=str(note).strip(),
        )
        expenses.append(expense)
        self.save(expenses)
        return expense

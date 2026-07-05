import json
import logging
import math
from functools import reduce
from typing import Any

logger = logging.getLogger(__name__)


def simple_search(transactions: list[dict[str, Any]], search_string: str) -> str:
    """Ищет транзакции по описанию или категории."""
    logger.info("Поиск по запросу: %s", search_string)
    query = search_string.lower()

    found = list(
        filter(
            lambda item: query in str(item.get("Описание", "")).lower()
            or query in str(item.get("Категория", "")).lower(),
            transactions,
        )
    )

    return json.dumps(found, ensure_ascii=False, indent=2)


def _round_up(amount: float, limit: int) -> float:
    """Округляет сумму вверх до ближайшего шага limit."""
    return math.ceil(amount / limit) * limit


def _get_savings(amount: float, limit: int) -> float:
    """Считает, сколько ушло бы в инвесткопилку."""
    if amount <= 0:
        return 0.0
    rounded_amount = _round_up(amount, limit)
    return rounded_amount - amount


def investment_bank(month: str, transactions: list[dict[str, Any]], limit: int) -> float:
    """Считает сумму, которую можно отложить в инвесткопилку за месяц."""
    logger.info("Расчет инвесткопилки за %s, шаг %s", month, limit)

    month_transactions = list(
        filter(
            lambda item: str(item.get("Дата операции", "")).startswith(month),
            transactions,
        )
    )

    amounts = map(lambda item: abs(float(item.get("Сумма операции", 0))), month_transactions)
    savings = map(lambda amount: _get_savings(amount, limit), amounts)

    return round(reduce(lambda total, value: total + value, savings, 0.0), 2)

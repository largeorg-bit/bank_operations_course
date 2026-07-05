import json
import logging
from typing import Any

import pandas as pd

from src.utils import (
    calculate_cashback,
    filter_transactions_by_date,
    format_transaction_date,
    get_card_digits,
    get_currency_rates,
    get_greeting,
    get_stock_prices,
    load_user_settings,
    read_excel_file,
)

logger = logging.getLogger(__name__)


def get_cards_info(transactions: pd.DataFrame) -> list[dict[str, float | str]]:
    """Считает траты и кешбэк по каждой карте."""
    expenses = transactions[transactions["Сумма платежа"] < 0].copy()
    cards = []

    for card_number, group in expenses.groupby("Номер карты"):
        total_spent = round(abs(group["Сумма платежа"].sum()), 2)
        cards.append(
            {
                "last_digits": get_card_digits(card_number),
                "total_spent": total_spent,
                "cashback": calculate_cashback(total_spent),
            }
        )

    return cards


def get_top_transactions(transactions: pd.DataFrame, count: int = 5) -> list[dict[str, Any]]:
    """Возвращает топ транзакций по сумме платежа."""
    top = transactions.nlargest(count, "Сумма платежа")

    result = []
    for _, row in top.iterrows():
        result.append(
            {
                "date": format_transaction_date(row["Дата операции"]),
                "amount": round(float(row["Сумма платежа"]), 2),
                "category": row["Категория"],
                "description": row["Описание"],
            }
        )

    return result


def main_page(date_time_str: str) -> str:
    """Формирует JSON-ответ для главной страницы."""
    logger.info("Формируем ответ для главной страницы: %s", date_time_str)

    transactions = read_excel_file()
    transactions = transactions[transactions["Статус"] == "OK"]
    month_transactions = filter_transactions_by_date(transactions, date_time_str)

    settings = load_user_settings()

    response = {
        "greeting": get_greeting(date_time_str),
        "cards": get_cards_info(month_transactions),
        "top_transactions": get_top_transactions(month_transactions),
        "currency_rates": get_currency_rates(settings["user_currencies"]),
        "stock_prices": get_stock_prices(settings["user_stocks"]),
    }

    return json.dumps(response, ensure_ascii=False, indent=2)

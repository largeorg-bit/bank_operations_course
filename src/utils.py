import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "operations.xls"
SETTINGS_PATH = PROJECT_ROOT / "user_settings.json"

CBR_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"


def read_excel_file(file_path: str | Path = DATA_PATH) -> pd.DataFrame:
    """Читает Excel-файл с транзакциями."""
    logger.info("Читаем файл: %s", file_path)
    return pd.read_excel(file_path)


def load_user_settings(settings_path: str | Path = SETTINGS_PATH) -> dict[str, Any]:
    """Загружает пользовательские настройки из JSON."""
    with open(settings_path, encoding="utf-8") as file:
        settings: dict[str, Any] = json.load(file)
    return settings


def get_greeting(date_time_str: str) -> str:
    """Возвращает приветствие в зависимости от времени."""
    current_time = datetime.strptime(date_time_str, "%Y-%m-%d %H:%M:%S")
    hour = current_time.hour

    if 6 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def filter_transactions_by_date(
    transactions: pd.DataFrame,
    date_time_str: str,
) -> pd.DataFrame:
    """Оставляет транзакции с начала месяца по указанную дату."""
    current_date = datetime.strptime(date_time_str, "%Y-%m-%d %H:%M:%S")
    start_date = current_date.replace(day=1, hour=0, minute=0, second=0)

    dates = pd.to_datetime(transactions["Дата операции"], dayfirst=True)
    mask = (dates >= start_date) & (dates <= current_date)
    filtered = transactions.loc[mask].copy()
    filtered["Дата операции"] = dates[mask]

    return filtered


def get_card_digits(card_number: str) -> str:
    """Возвращает последние 4 цифры номера карты."""
    digits = "".join(char for char in str(card_number) if char.isdigit())
    return digits[-4:]


def calculate_cashback(total_spent: float) -> float:
    """Считает кешбэк: 1 рубль на каждые 100 рублей."""
    return round(total_spent / 100, 2)


def get_currency_rates(currencies: list[str]) -> list[dict[str, float | str]]:
    """Получает курсы валют с сайта ЦБ РФ."""
    response = requests.get(CBR_URL, timeout=10)
    response.raise_for_status()
    data = response.json()

    rates = []
    for currency in currencies:
        currency_info = data["Valute"].get(currency)
        if currency_info is None:
            logger.warning("Валюта %s не найдена", currency)
            continue
        rate = round(currency_info["Value"] / currency_info["Nominal"], 2)
        rates.append({"currency": currency, "rate": rate})

    return rates


def get_stock_prices(stocks: list[str]) -> list[dict[str, float | str]]:
    """Получает текущие цены акций."""
    api_key = os.getenv("FINNHUB_API_KEY")
    prices: list[dict[str, float | str]] = []

    for stock in stocks:
        price = _get_stock_price(stock, api_key)
        if price is not None:
            prices.append({"stock": stock, "price": price})

    return prices


def _get_stock_price(stock: str, api_key: str | None) -> float | None:
    """Получает цену одной акции."""
    if api_key:
        url = "https://finnhub.io/api/v1/quote"
        response = requests.get(url, params={"symbol": stock, "token": api_key}, timeout=10)
        response.raise_for_status()
        price = response.json().get("c")
        if price:
            return round(float(price), 2)

    response = requests.get(
        YAHOO_CHART_URL.format(symbol=stock),
        timeout=10,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    response.raise_for_status()
    result = response.json()["chart"]["result"][0]
    price = result["meta"]["regularMarketPrice"]
    return round(float(price), 2)


def format_transaction_date(date_value: Any) -> str:
    """Форматирует дату транзакции в DD.MM.YYYY."""
    return str(pd.to_datetime(date_value, dayfirst=True).strftime("%d.%m.%Y"))

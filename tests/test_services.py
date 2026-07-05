import json

from src.services import investment_bank, simple_search


def test_simple_search():
    transactions = [
        {"Описание": "Лента", "Категория": "Супермаркеты"},
        {"Описание": "Ozon.ru", "Категория": "Различные товары"},
        {"Описание": "Такси", "Категория": "Транспорт"},
    ]

    result = json.loads(simple_search(transactions, "лент"))

    assert len(result) == 1
    assert result[0]["Описание"] == "Лента"


def test_simple_search_by_category():
    transactions = [
        {"Описание": "Покупка", "Категория": "Супермаркеты"},
        {"Описание": "Покупка", "Категория": "Транспорт"},
    ]

    result = json.loads(simple_search(transactions, "транспорт"))

    assert len(result) == 1
    assert result[0]["Категория"] == "Транспорт"


def test_investment_bank():
    transactions = [
        {"Дата операции": "2021-12-01", "Сумма операции": -1712},
        {"Дата операции": "2021-12-15", "Сумма операции": -100},
        {"Дата операции": "2021-11-30", "Сумма операции": -500},
    ]

    result = investment_bank("2021-12", transactions, 50)

    assert result == 38.0

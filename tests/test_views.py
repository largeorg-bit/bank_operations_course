import json
from unittest.mock import patch

import pandas as pd

from src.views import get_cards_info, get_top_transactions, main_page


def test_get_cards_info():
    data = pd.DataFrame(
        {
            "Номер карты": ["*5814", "*5814", "*7512"],
            "Сумма платежа": [-1000.0, -262.0, -7.94],
        }
    )

    cards = get_cards_info(data)

    assert len(cards) == 2
    assert cards[0]["last_digits"] == "5814"
    assert cards[0]["total_spent"] == 1262.0
    assert cards[0]["cashback"] == 12.62


def test_get_top_transactions():
    data = pd.DataFrame(
        {
            "Дата операции": ["20.12.2021", "21.12.2021"],
            "Сумма платежа": [100.0, 500.0],
            "Категория": ["Еда", "Транспорт"],
            "Описание": ["Магазин", "Такси"],
        }
    )

    top = get_top_transactions(data, count=1)

    assert len(top) == 1
    assert top[0]["amount"] == 500.0
    assert top[0]["category"] == "Транспорт"


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
@patch("src.views.read_excel_file")
def test_main_page(mock_read, mock_currency, mock_stocks):
    mock_read.return_value = pd.DataFrame(
        {
            "Дата операции": ["20.12.2021 12:00:00"],
            "Статус": ["OK"],
            "Номер карты": ["*5814"],
            "Сумма платежа": [-100.0],
            "Категория": ["Еда"],
            "Описание": ["Магазин"],
        }
    )
    mock_currency.return_value = [{"currency": "USD", "rate": 73.21}]
    mock_stocks.return_value = [{"stock": "AAPL", "price": 150.12}]

    result = json.loads(main_page("2021-12-20 14:00:00"))

    assert result["greeting"] == "Добрый день"
    assert "cards" in result
    assert "top_transactions" in result

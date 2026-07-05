import pandas as pd

from src.reports import spending_by_category


def test_spending_by_category():
    data = pd.DataFrame(
        {
            "Дата операции": [
                "01.10.2021 10:00:00",
                "15.11.2021 10:00:00",
                "10.12.2021 10:00:00",
                "10.12.2021 11:00:00",
            ],
            "Категория": ["Супермаркеты", "Супермаркеты", "Супермаркеты", "Транспорт"],
            "Сумма платежа": [-100.0, -200.0, -300.0, -50.0],
        }
    )

    result = spending_by_category(data, "Супермаркеты", "2021-12-20")

    assert len(result) == 3
    assert result.loc["2021-12", "total"] == 300.0

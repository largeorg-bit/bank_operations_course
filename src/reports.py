import functools
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar

import pandas as pd

logger = logging.getLogger(__name__)

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports_output"

F = TypeVar("F", bound=Callable[..., Any])


def report(filename: Optional[str] = None) -> Callable[[F], F]:
    """Декоратор для сохранения результата отчета в файл."""

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = func(*args, **kwargs)
            REPORTS_DIR.mkdir(exist_ok=True)

            if filename:
                file_path = REPORTS_DIR / filename
            else:
                file_path = REPORTS_DIR / f"{func.__name__}_report.txt"

            with open(file_path, "w", encoding="utf-8") as file:
                file.write(result.to_string())

            logger.info("Отчет сохранен в %s", file_path)
            return result

        return wrapper  # type: ignore[return-value]

    return decorator


def _get_three_months_range(date_str: str) -> tuple[datetime, datetime]:
    """Возвращает диапазон последних трех месяцев."""
    end_date = datetime.strptime(date_str, "%Y-%m-%d")
    start_month = end_date.month - 2
    start_year = end_date.year

    if start_month <= 0:
        start_month += 12
        start_year -= 1

    start_date = datetime(start_year, start_month, 1)
    return start_date, end_date


@report()
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> pd.DataFrame:
    """Возвращает траты по категории за последние три месяца."""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    logger.info("Отчет по категории '%s' на дату %s", category, date)

    start_date, end_date = _get_three_months_range(date)
    dates = pd.to_datetime(transactions["Дата операции"], dayfirst=True)

    filtered = transactions[
        (dates >= start_date)
        & (dates <= end_date)
        & (transactions["Категория"] == category)
        & (transactions["Сумма платежа"] < 0)
    ].copy()

    filtered["month"] = pd.to_datetime(filtered["Дата операции"], dayfirst=True).dt.to_period("M")

    result = filtered.groupby("month")["Сумма платежа"].sum().abs().round(2).to_frame(name="total")

    return result

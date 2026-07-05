import logging

from src.services import investment_bank, simple_search
from src.utils import read_excel_file
from src.views import main_page

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def run_demo() -> None:
    """Демонстрация работы основных функций."""
    date_time = "2021-12-20 14:30:00"

    print("=== Главная страница ===")
    print(main_page(date_time))

    transactions_df = read_excel_file()
    transactions_list = transactions_df.to_dict(orient="records")

    print("\n=== Простой поиск ===")
    print(simple_search(transactions_list, "Лента"))

    print("\n=== Инвесткопилка ===")
    savings = investment_bank("2021-12", transactions_list, 50)
    print(f"Отложено за декабрь 2021: {savings} руб.")


if __name__ == "__main__":
    run_demo()

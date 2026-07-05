import pytest

from src.utils import calculate_cashback, get_card_digits, get_greeting


def test_get_greeting_morning():
    assert get_greeting("2021-12-20 08:00:00") == "Доброе утро"


def test_get_greeting_day():
    assert get_greeting("2021-12-20 14:00:00") == "Добрый день"


def test_get_greeting_evening():
    assert get_greeting("2021-12-20 20:00:00") == "Добрый вечер"


def test_get_greeting_night():
    assert get_greeting("2021-12-20 02:00:00") == "Доброй ночи"


def test_calculate_cashback():
    assert calculate_cashback(1262.00) == 12.62
    assert calculate_cashback(7.94) == 0.08


def test_get_card_digits():
    assert get_card_digits("*7197") == "7197"
    assert get_card_digits("5814") == "5814"

"""
Тесты для сервисов.
"""
import pytest
import pandas as pd
from datetime import datetime
from src.services import (
    profitable_cashback_categories,
    simple_search,
    find_phone_numbers
)


@pytest.fixture
def sample_transactions():
    """Фикстура с тестовыми транзакциями."""
    return [
        {
            'Дата операции': '2021-12-31 16:44:00',
            'Категория': 'Супермаркеты',
            'Сумма операции': -160.89,
            'Бонусы (включая кэшбэк)': 3.0,
            'Описание': 'Магнит'
        },
        {
            'Дата операции': '2021-12-31 16:42:04',
            'Категория': 'Супермаркеты',
            'Сумма операции': -64.0,
            'Бонусы (включая кэшбэк)': 1.0,
            'Описание': 'Колхоз'
        },
        {
            'Дата операции': '2021-11-15 10:30:00',
            'Категория': 'Такси',
            'Сумма операции': -250.0,
            'Бонусы (включая кэшбэк)': 0.0,
            'Описание': 'Яндекс Такси +7 999 123-45-67'
        }
    ]


def test_profitable_cashback_categories(sample_transactions):
    """Тест анализа выгодных категорий кешбэка."""
    result = profitable_cashback_categories(2021, 12, sample_transactions)

    assert result['status'] == 'success'
    assert len(result['data']) > 0
    assert result['data'][0]['Категория'] == 'Супермаркеты'


def test_simple_search(sample_transactions):
    """Тест простого поиска."""
    result = simple_search("Магнит", sample_transactions)

    assert result['status'] == 'success'
    assert result['results_count'] == 1
    assert result['query'] == 'Магнит'


def test_find_phone_numbers(sample_transactions):
    """Тест поиска телефонных номеров."""
    result = find_phone_numbers(sample_transactions)

    assert result['status'] == 'success'
    assert result['transactions_with_phones'] == 1
"""
Сервисы для анализа транзакций.
"""
import pandas as pd
import json
import logging
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from src.utils import convert_to_json_serializable

logger = logging.getLogger(__name__)


def profitable_cashback_categories(year: int, month: int,
                                   transactions: List[Dict]) -> Dict[str, Any]:
    """
    Выгодные категории повышенного кешбэка.

    Args:
        year: Год для анализа
        month: Месяц для анализа
        transactions: Список транзакций

    Returns:
        Словарь с результатами анализа
    """
    try:
        df = pd.DataFrame(transactions)
        df['Дата операции'] = pd.to_datetime(df['Дата операции'])

        # Фильтруем по году и месяцу
        filtered_df = df[
            (df['Дата операции'].dt.year == year) &
            (df['Дата операции'].dt.month == month)
            ]

        # Анализируем категории с кешбэком
        cashback_categories = filtered_df[filtered_df['Бонусы (включая кэшбэк)'] > 0]

        if cashback_categories.empty:
            return {
                "status": "success",
                "data": [],
                "message": "Нет данных о кешбэке за указанный период"
            }

        category_stats = cashback_categories.groupby('Категория').agg({
            'Сумма операции': 'sum',
            'Бонусы (включая кэшбэк)': 'sum'
        }).reset_index()

        # Рассчитываем процент кешбэка
        category_stats['Процент кешбэка'] = (
                category_stats['Бонусы (включая кэшбэк)'] /
                abs(category_stats['Сумма операции']) * 100
        )

        # Сортируем по проценту кешбэка
        category_stats = category_stats.sort_values('Процент кешбэка', ascending=False)

        result = {
            "status": "success",
            "data": convert_to_json_serializable(category_stats),
            "period": f"{year}-{month:02d}"
        }

        logger.info(f"Проанализировано {len(category_stats)} категорий с кешбэком")
        return result

    except Exception as e:
        logger.error(f"Ошибка анализа категорий кешбэка: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def simple_search(query: str, transactions: List[Dict]) -> Dict[str, Any]:
    """
    Простой поиск по транзакциям.

    Args:
        query: Строка для поиска
        transactions: Список транзакций

    Returns:
        Словарь с результатами поиска
    """
    try:
        df = pd.DataFrame(transactions)

        # Поиск по различным полям
        mask = (
                df['Категория'].str.contains(query, case=False, na=False) |
                df['Описание'].str.contains(query, case=False, na=False) |
                df['MCC'].astype(str).str.contains(query, na=False)
        )

        results = df[mask]

        return {
            "status": "success",
            "query": query,
            "results_count": len(results),
            "data": convert_to_json_serializable(results)
        }

    except Exception as e:
        logger.error(f"Ошибка поиска: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


def find_phone_numbers(transactions: List[Dict]) -> Dict[str, Any]:
    """
    Поиск транзакций с телефонными номерами.

    Args:
        transactions: Список транзакций

    Returns:
        Словарь с найденными номерами
    """
    try:
        df = pd.DataFrame(transactions)

        # Регулярное выражение для поиска телефонных номеров
        phone_pattern = r'(\+7|8)[\s\-]?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}'

        phone_transactions = df[
            df['Описание'].str.contains(phone_pattern, na=False, regex=True)
        ]

        # Извлекаем номера телефонов
        phones_found = []
        for desc in phone_transactions['Описание']:
            matches = re.findall(phone_pattern, str(desc))
            phones_found.extend(matches)

        return {
            "status": "success",
            "transactions_with_phones": len(phone_transactions),
            "unique_phones": len(set(phones_found)),
            "data": convert_to_json_serializable(phone_transactions)
        }

    except Exception as e:
        logger.error(f"Ошибка поиска телефонных номеров: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
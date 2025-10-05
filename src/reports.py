"""
Отчеты по транзакциям.
"""
import pandas as pd
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from src.utils import convert_to_json_serializable

logger = logging.getLogger(__name__)


def report_decorator(func):
    """
    Декоратор для записи результатов отчета в файл.
    """

    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)

        # Генерируем имя файла
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{func.__name__}_{timestamp}.json"

        # Записываем результат в файл
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2, default=str)
            logger.info(f"Отчет сохранен в файл: {filename}")
        except Exception as e:
            logger.error(f"Ошибка сохранения отчета: {e}")

        return result

    return wrapper


def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    """
    Анализ трат по категории за последние 3 месяца.

    Args:
        transactions: DataFrame с транзакциями
        category: Категория для анализа
        date: Дата отсчета (по умолчанию текущая дата)

    Returns:
        DataFrame с результатами анализа
    """
    try:
        df = transactions.copy()
        df['Дата операции'] = pd.to_datetime(df['Дата операции'])

        # Определяем дату отсчета
        if date is None:
            current_date = datetime.now()
        else:
            current_date = pd.to_datetime(date)

        # Вычисляем дату начала периода (3 месяца назад)
        start_date = current_date - timedelta(days=90)

        # Фильтруем транзакции
        period_transactions = df[
            (df['Дата операции'] >= start_date) &
            (df['Дата операции'] <= current_date) &
            (df['Категория'] == category) &
            (df['Сумма операции'] < 0)  # Только расходы
            ]

        # Группируем по месяцам
        period_transactions['Месяц'] = period_transactions['Дата операции'].dt.to_period('M')
        monthly_spending = period_transactions.groupby('Месяц').agg({
            'Сумма операции': 'sum',
            'Описание': 'count'
        }).rename(columns={
            'Сумма операции': 'Общая сумма',
            'Описание': 'Количество операций'
        })

        # Абсолютное значение суммы (транзакции отрицательные)
        monthly_spending['Общая сумма'] = abs(monthly_spending['Общая сумма'])

        logger.info(f"Проанализированы траты по категории '{category}' за последние 3 месяца")
        return monthly_spending.reset_index()

    except Exception as e:
        logger.error(f"Ошибка анализа трат по категории: {e}")
        return pd.DataFrame()


@report_decorator
def spending_by_category_report(transactions: pd.DataFrame,
                                category: str,
                                date: Optional[str] = None) -> Dict[str, Any]:
    """
    Отчет по тратам по категории.
    """
    result = spending_by_category(transactions, category, date)

    return {
        "status": "success",
        "category": category,
        "period": "3 месяца",
        "data": convert_to_json_serializable(result)
    }


def spending_by_weekday(transactions: pd.DataFrame,
                        date: Optional[str] = None) -> pd.DataFrame:
    """
    Средние траты по дням недели за последние 3 месяца.

    Args:
        transactions: DataFrame с транзакциями
        date: Дата отсчета (по умолчанию текущая дата)

    Returns:
        DataFrame со средними тратами по дням недели
    """
    try:
        df = transactions.copy()
        df['Дата операции'] = pd.to_datetime(df['Дата операции'])

        # Определяем дату отсчета
        if date is None:
            current_date = datetime.now()
        else:
            current_date = pd.to_datetime(date)

        # Вычисляем дату начала периода (3 месяца назад)
        start_date = current_date - timedelta(days=90)

        # Фильтруем транзакции (только расходы)
        period_transactions = df[
            (df['Дата операции'] >= start_date) &
            (df['Дата операции'] <= current_date) &
            (df['Сумма операции'] < 0)
            ]

        # Добавляем день недели (0 - понедельник, 6 - воскресенье)
        period_transactions['День недели'] = period_transactions['Дата операции'].dt.dayofweek
        period_transactions['День недели (название)'] = period_transactions['Дата операции'].dt.day_name()

        # Группируем по дню недели
        weekday_spending = period_transactions.groupby(['День недели', 'День недели (название)']).agg({
            'Сумма операции': 'mean',
            'Описание': 'count'
        }).rename(columns={
            'Сумма операции': 'Средняя сумма',
            'Описание': 'Количество операций'
        })

        # Абсолютное значение средней суммы
        weekday_spending['Средняя сумма'] = abs(weekday_spending['Средняя сумма'])

        logger.info("Проанализированы средние траты по дням недели")
        return weekday_spending.reset_index().sort_values('День недели')

    except Exception as e:
        logger.error(f"Ошибка анализа трат по дням недели: {e}")
        return pd.DataFrame()


@report_decorator
def spending_by_weekday_report(transactions: pd.DataFrame,
                               date: Optional[str] = None) -> Dict[str, Any]:
    """
    Отчет по тратам по дням недели.
    """
    result = spending_by_weekday(transactions, date)

    return {
        "status": "success",
        "period": "3 месяца",
        "data": convert_to_json_serializable(result)
    }
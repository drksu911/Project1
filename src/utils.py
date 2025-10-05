"""
Утилиты для работы с данными.
"""
import pandas as pd
import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_transactions_from_excel(file_path: str) -> pd.DataFrame:
    """
    Загружает транзакции из Excel файла.

    Args:
        file_path: Путь к Excel файлу

    Returns:
        DataFrame с транзакциями
    """
    try:
        df = pd.read_excel(file_path, sheet_name='Отчет по операциям')
        logger.info(f"Успешно загружено {len(df)} транзакций")
        return df
    except Exception as e:
        logger.error(f"Ошибка загрузки файла: {e}")
        raise


def filter_transactions_by_date(transactions: pd.DataFrame,
                                start_date: Optional[str] = None,
                                end_date: Optional[str] = None) -> pd.DataFrame:
    """
    Фильтрует транзакции по дате.

    Args:
        transactions: DataFrame с транзакциями
        start_date: Начальная дата (включительно)
        end_date: Конечная дата (включительно)

    Returns:
        Отфильтрованный DataFrame
    """
    df = transactions.copy()
    df['Дата операции'] = pd.to_datetime(df['Дата операции'])

    if start_date:
        start_dt = pd.to_datetime(start_date)
        df = df[df['Дата операции'] >= start_dt]

    if end_date:
        end_dt = pd.to_datetime(end_date)
        df = df[df['Дата операции'] <= end_dt]

    return df


def convert_to_json_serializable(data: Any) -> Any:
    """
    Конвертирует данные в JSON-сериализуемый формат.
    """
    if isinstance(data, pd.DataFrame):
        return data.to_dict('records')
    elif isinstance(data, pd.Timestamp):
        return data.isoformat()
    elif isinstance(data, (pd.Series, pd.Index)):
        return data.tolist()
    return data
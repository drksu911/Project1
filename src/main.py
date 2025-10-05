"""
Главный модуль для запуска приложения.
"""
import pandas as pd
import json
from src.utils import load_transactions_from_excel
from src.services import (
    profitable_cashback_categories,
    simple_search,
    find_phone_numbers
)
from src.reports import (
    spending_by_category_report,
    spending_by_weekday_report
)


def main():
    """
    Основная функция приложения.
    """
    try:
        # Загружаем данные
        print("Загрузка данных...")
        transactions_df = load_transactions_from_excel('data/operations.xlsx')
        transactions_list = transactions_df.to_dict('records')

        # Демонстрация сервисов
        print("\n=== Анализ выгодных категорий кешбэка ===")
        cashback_result = profitable_cashback_categories(2021, 12, transactions_list)
        print(f"Категории с кешбэком: {len(cashback_result.get('data', []))}")

        print("\n=== Простой поиск ===")
        search_result = simple_search("Магнит", transactions_list)
        print(f"Найдено результатов: {search_result['results_count']}")

        print("\n=== Поиск телефонных номеров ===")
        phones_result = find_phone_numbers(transactions_list)
        print(f"Транзакций с телефонами: {phones_result['transactions_with_phones']}")

        # Демонстрация отчетов
        print("\n=== Отчет по тратам по категории ===")
        category_report = spending_by_category_report(transactions_df, "Супермаркеты", "2021-12-31")
        print(f"Отчет по категории создан")

        print("\n=== Отчет по тратам по дням недели ===")
        weekday_report = spending_by_weekday_report(transactions_df, "2021-12-31")
        print(f"Отчет по дням недели создан")

        print("\nВсе операции завершены успешно!")

    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    main()
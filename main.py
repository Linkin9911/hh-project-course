from typing import Any
from typing import List


from db_initializer import create_database
from db_initializer import create_tables
from db_manager import DBManager
from hh_api import get_employer_by_id
from hh_api import get_top_employers
from hh_api import get_vacancies_by_employer


def load_data_to_db() -> None:
    """Загружает данные о 10 компаниях и их вакансиях в БД."""
    print("Загрузка данных в базу данных...")

    # Берем топ-20 и выбираем первые 10
    top_employers = get_top_employers(limit=20)
    selected_employers = top_employers[:10]

    db = DBManager()

    for emp in selected_employers:
        emp_data = get_employer_by_id(emp["id"])
        if not emp_data:
            continue

        # ИСПРАВЛЕНИЕ 1: гарантируем str вместо None для url и alternate_url
        url = emp_data.get("url") or ""
        alternate_url = emp_data.get("alternate_url") or ""

        # Вставляем работодателя
        db_emp_id = db.insert_employer(
            hh_id=emp_data["id"],
            name=emp_data["name"],
            url=url,
            alternate_url=alternate_url,
        )

        # Получаем и вставляем вакансии
        vacancies = get_vacancies_by_employer(emp_data["id"])

        # ИСПРАВЛЕНИЕ 2: проверяем, что db_emp_id не None, прежде чем передавать его как int
        if db_emp_id is not None and vacancies:
            db.insert_vacancies(db_emp_id, vacancies)

        print(f"Обработан работодатель: {emp_data['name']} ({len(vacancies)} вакансий)")

    print("Загрузка данных завершена.")


def print_results(title: str, data: List[Any]) -> None:
    """Выводит результаты в человекочитаемом формате."""
    print(f"\n--- {title} ---")
    if not data:
        print("Нет данных.")
        return

    for item in data:
        if isinstance(item, tuple):
            # Для статистики компаний: item — это кортеж (name, count)
            # Исправляем вывод: раньше ты печатал одно и то же дважды
            company_name = item[0]
            vacancy_count = item[1]
            print(f"Компания: {company_name}, Вакансий: {vacancy_count}")
        elif isinstance(item, dict):
            sal_from = item.get("salary_from") or 0
            sal_to = item.get("salary_to") or 0
            currency = item.get("currency") or item.get("salary_currency") or "RUB"
            salary_str = f"{sal_from}-{sal_to} {currency}"

            company_name = item.get("company_name") or item.get("name") or "Неизвестно"
            title_vac = item.get("title") or "Без названия"
            link = item.get("alternate_url") or "Нет ссылки"

            print(f"Компания: {company_name}")
            print(f"Вакансия: {title_vac}")
            print(f"Зарплата: {salary_str}")
            print(f"Ссылка: {link}")
            print("-" * 30)


def show_menu() -> None:
    """Отображает меню взаимодействия с пользователем."""
    print("\n=== МЕНЮ ===")
    print("1. Показать статистику по компаниям (кол-во вакансий)")
    print("2. Показать все вакансии")
    print("3. Показать среднюю зарплату")
    print("4. Показать вакансии выше средней зарплаты")
    print("5. Поиск вакансий по ключевому слову (например, python)")
    print("6. Перезагрузить данные из API (очистить и загрузить заново)")
    print("0. Выход")


def handle_search(db: DBManager) -> None:
    """Обрабатывает поиск по ключевому слову."""
    keyword = input("Введите ключевое слово для поиска вакансий (например, python): ").strip()
    if not keyword:
        print("Ключевое слово не введено.")
        return

    results = db.get_vacancies_with_keyword(keyword)
    print_results(f"Результаты поиска по слову '{keyword}'", results)


def reset_data(db: DBManager) -> None:
    """Очищает таблицы для повторной загрузки."""
    confirm = input("Вы уверены, что хотите очистить таблицы и загрузить данные заново? (да/нет): ").strip().lower()
    if confirm != "да":
        print("Операция отменена.")
        return

    with db.conn:
        with db.conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE vacancies, employers RESTART IDENTITY;")
    print("Таблицы очищены. Данные будут загружены заново.")
    load_data_to_db()


def main() -> None:
    # 1. Инициализация БД (создание БД и таблиц)
    create_database()
    create_tables()

    db = DBManager()

    with db.conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM employers;")
        count_row = cur.fetchone()

    # ИСПРАВЛЕНИЕ 3: count_row — это кортеж, нужно брать count_row[0]
    count = count_row[0] if count_row else 0

    if count == 0:
        load_data_to_db()
    else:
        print("Данные уже загружены в БД.")

    # 3. Интерактивное меню
    while True:
        show_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            stats = db.get_companies_and_vacancies_count()
            print_results("Статистика по компаниям", stats)

        elif choice == "2":
            all_vac = db.get_all_vacancies()
            print_results("Все вакансии", all_vac)

        elif choice == "3":
            avg_sal = db.get_avg_salary()
            if avg_sal:
                print(f"\nСредняя зарплата (от): {avg_sal:.2f} RUB")
            else:
                print("\nНет данных для расчета средней зарплаты.")

        elif choice == "4":
            high_sal = db.get_vacancies_with_higher_salary()

            if not high_sal:
                print("Нет вакансий выше средней зарплаты.")
            else:
                print("--- Вакансии выше средней зарплаты ---")
                for i, v in enumerate(high_sal, 1):
                    # Безопасное получение зарплаты
                    salary_val = v.get("salary_from", 0)
                    if hasattr(salary_val, "to_integral_value"):
                        salary_val = int(salary_val)

                    company = v.get("company", "Неизвестно")
                    title_vac = v.get("title", "Без названия")
                    currency = v.get("currency", "RUB")
                    url = v.get("url", "Нет ссылки")

                    print(f"{i}. {company}: {title_vac}")
                    print(f"   Зарплата: от {salary_val} {currency}")
                    print(f"   Ссылка: {url}")
                print("---------------------------------------")

        elif choice == "5":
            handle_search(db)

        elif choice == "6":
            reset_data(db)

        elif choice == "0":
            print("Выход из программы.")
            break
        else:
            print("Неверный выбор, попробуйте снова.")


if __name__ == "__main__":
    main()

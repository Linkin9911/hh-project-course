import pytest
from src.db_manager import DBManager


def get_clean_db_manager():
    """Создает менеджер для тестовой БД и очищает таблицы перед каждым тестом."""
    db = DBManager(db_name="hh_vacancies_test")
    try:
        with db.conn.cursor() as cur:
            # Очищаем таблицы, сбрасываем счетчики ID
            cur.execute("TRUNCATE TABLE vacancies, employers RESTART IDENTITY CASCADE;")
        db.conn.commit()
    except Exception as e:
        pytest.fail(f"Не удалось очистить тестовую БД: {e}")
    return db


def test_insert_employer_and_get_all_vacancies():
    # 1. Получаем чистый экземпляр БД
    db = get_clean_db_manager()

    # 2. Вставляем работодателя
    employer_id = db.insert_employer(
        hh_id=12345,
        name="Test Company",
        url="https://hh.ru/employer/12345",
        alternate_url="https://hh.ru/employer/12345"
    )

    # Проверка, что ID вернулся корректно (число, а не кортеж)
    assert isinstance(employer_id, int), f"Ожидался int ID, а получено: {type(employer_id)}"

    # 3. Вставляем вакансии
    # ВАЖНО: Используем insert_vacancies (с 's') и передаем список словарей,
    # потому что так написан твой метод в db_manager.py
    vacancies_to_insert = [
        {
            "name": "Python Developer",
            "salary": {"from": 150000, "to": 200000},
            "currency": "RUB",
            "alternate_url": "https://hh.ru/vacancy/1"
        },
        {
            "name": "Junior Python",
            "salary": {"from": 80000, "to": 120000},
            "currency": "RUB",
            "alternate_url": "https://hh.ru/vacancy/2"
        }
    ]

    db.insert_vacancies(employer_id=employer_id, vacancies_data=vacancies_to_insert)

    # 4. Получаем всё обратно
    all_vac = db.get_all_vacancies()

    # 5. Создаем список того, что мы ОЖИДАЕМ получить.
    # Формат совпадает с тем, что возвращает get_all_vacancies
    expected_vacancies = [
        ("Test Company", "Python Developer", 150000, 200000, "RUB", "https://hh.ru/vacancy/1"),
        ("Test Company", "Junior Python", 80000, 120000, "RUB", "https://hh.ru/vacancy/2")
    ]

    # 6. Сравниваем списки целиком.
    assert len(all_vac) == len(expected_vacancies), f"Количество вакансий не совпадает: {all_vac}"
    assert all_vac == expected_vacancies, f"Данные не совпадают!\nПолучено: {all_vac}\nОжидается: {expected_vacancies}"


def test_get_avg_salary_empty_db():
    db = get_clean_db_manager()
    avg = db.get_avg_salary()
    assert avg == 0.0, f"Средняя зарплата в пустой БД должна быть 0, а получено: {avg}"

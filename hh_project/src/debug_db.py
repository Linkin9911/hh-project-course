import psycopg2
from config import DB_HOST
from config import DB_NAME
from config import DB_PASSWORD
from config import DB_PORT
from config import DB_USER


def main() -> None:  # Добавляем -> None
    # Подключение к базе данных
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )
    cur = conn.cursor()

    print("✅ Конфигурация успешно загружена!")

    # --- БЛОК 1: Сырые данные (для проверки) ---
    cur.execute("""
        SELECT e.name AS company_name, v.title, v.salary_from, v.currency
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
    """)
    rows = cur.fetchall()
    print(f"\n📋 DEBUG: База реально видит {len(rows)} вакансий:")
    for r in rows:
        # Используем правильные индексы
        print(f"- {r[0]} | {r[1]} | {r[2]} {r[3]}")

    # --- БЛОК 2: Средняя зарплата по компаниям (Агрегация) ---
    cur.execute("""
        SELECT e.name, ROUND(AVG(v.salary_from), 2) AS avg_salary
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
        GROUP BY e.name
        ORDER BY avg_salary DESC
    """)
    companies_stats = cur.fetchall()
    print(f"\n📊 Средняя зарплата по компаниям:")
    for company, avg_sal in companies_stats:
        print(f"- {company}: {avg_sal} RUB")

    # --- БЛОК 3: Анализ по технологиям (ИСПРАВЛЕННЫЙ) ---
    tech_keywords = ["Python", "Data", "Frontend", "QA", "React", "Spark"]
    print(f"\n🔍 Распределение вакансий по технологиям:")

    for tech in tech_keywords:
        cur.execute(
            """
            SELECT COUNT(*) 
            FROM vacancies 
            WHERE title ILIKE %s
        """,
            (f"%{tech}%",),
        )

        count_row = cur.fetchone()
        # Берём первый элемент кортежа
        count = count_row[0] if count_row else 0

        if count > 0:
            print(f"- {tech}: {count} вакансий")

    # --- БЛОК 4: Самая высокооплачиваемая вакансия ---
    cur.execute("""
        SELECT e.name, v.title, v.salary_from
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.id
        ORDER BY v.salary_from DESC
        LIMIT 1
    """)
    top_vacancy = cur.fetchone()
    if top_vacancy:
        # Используем правильные индексы
        print(
            f"\n🏆 Самая высокая зарплата: {top_vacancy[2]} RUB в компании '{top_vacancy[0]}' на позиции '{top_vacancy[1]}'"
        )

    # Закрываем соединение
    cur.close()
    conn.close()

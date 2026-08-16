import psycopg2

# Конфиг — скопируй из своего config.py
DB_NAME = "hh_vacancies"
DB_USER = "postgres"
DB_PASSWORD = "Kesha040318"
DB_HOST = "localhost"
DB_PORT = 5432

conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
cur = conn.cursor()

try:
    # 1. Добавляем работодателей, если их ещё нет
    cur.execute(
        """
        INSERT INTO employers (hh_id, name, url, alternate_url) 
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (hh_id) DO NOTHING;
    """,
        (999001, "Яндекс Технологии", "https://yandex.ru", "https://hh.ru/employer/999001"),
    )

    cur.execute(
        """
        INSERT INTO employers (hh_id, name, url, alternate_url) 
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (hh_id) DO NOTHING;
    """,
        (999002, "VK Group", "https://vk.company", "https://hh.ru/employer/999002"),
    )

    # 2. Получаем их реальные ID из базы
    cur.execute("SELECT id FROM employers WHERE hh_id = %s;", (999001,))
    y_id = cur.fetchone()[0]

    cur.execute("SELECT id FROM employers WHERE hh_id = %s;", (999002,))
    vk_id = cur.fetchone()[0]

    # 3. Вставляем тестовые вакансии (теперь точно в правильную колонку currency)
    vacancies = [
        (y_id, "Python-разработчик (Backend)", 120000, 180000, "RUB", "https://hh.ru/vacancy/1001"),
        (y_id, "Data Engineer (Spark)", 150000, 220000, "RUB", "https://hh.ru/vacancy/1002"),
        (vk_id, "Frontend-разработчик (React)", 110000, 170000, "RUB", "https://hh.ru/vacancy/2001"),
        (vk_id, "QA Engineer (Automation)", 90000, 130000, "RUB", "https://hh.ru/vacancy/2002"),
    ]

    cur.executemany(
        """
        INSERT INTO vacancies (employer_id, title, salary_from, salary_to, currency, alternate_url)
        VALUES (%s, %s, %s, %s, %s, %s);
    """,
        vacancies,
    )

    conn.commit()
    print("✅ Тестовые данные успешно добавлены!")

except Exception as e:
    conn.rollback()
    print(f"❌ Ошибка: {e}")
finally:
    cur.close()
    conn.close()

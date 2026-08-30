import psycopg2
from config import DB_HOST
from config import DB_NAME
from config import DB_PASSWORD
from config import DB_PORT
from config import DB_USER


def main() -> None:  # Добавляем -> None
    """Основная функция для наполнения базы тестовыми данными."""
    conn = None
    cur = None

    try:
        # Подключение к БД
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
        )
        cur = conn.cursor()
        print("✅ Подключение к базе данных успешно.")

        # 1. Добавляем работодателей (если их еще нет)
        employers_data = [
            (999001, "Яндекс Технологии", "https://yandex.ru", "https://hh.ru/employer/999001"),
            (999002, "VK Group", "https://vk.company", "https://hh.ru/employer/999002"),
        ]

        insert_emp_query = """
            INSERT INTO employers (hh_id, name, url, alternate_url) 
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (hh_id) DO NOTHING;
        """

        cur.executemany(insert_emp_query, employers_data)
        print("✅ Работодатели добавлены (или уже существовали).")

        # 2. Получаем их реальные ID из базы (ВАЖНО: берем первый элемент кортежа)
        cur.execute("SELECT id FROM employers WHERE hh_id = %s;", (999001,))
        y_id_row = cur.fetchone()
        y_id = y_id_row if y_id_row else None

        cur.execute("SELECT id FROM employers WHERE hh_id = %s;", (999002,))
        vk_id_row = cur.fetchone()
        vk_id = vk_id_row if vk_id_row else None

        # Проверка: если ID не получены, дальше идти нельзя
        if not y_id or not vk_id:
            print("❌ Ошибка: не удалось получить ID работодателей. Проверьте, созданы ли таблицы.")
            return  # Теперь return допустим, так как мы внутри функции main()

        # 3. Вставляем тестовые вакансии
        vacancies = [
            (y_id, "Python-разработчик (Backend)", 120000, 180000, "RUB", "https://hh.ru/vacancy/1001"),
            (y_id, "Data Engineer (Spark)", 150000, 220000, "RUB", "https://hh.ru/vacancy/1002"),
            (vk_id, "Frontend-разработчик (React)", 110000, 170000, "RUB", "https://hh.ru/vacancy/2001"),
            (vk_id, "QA Engineer (Automation)", 90000, 130000, "RUB", "https://hh.ru/vacancy/2002"),
        ]

        insert_vac_query = """
            INSERT INTO vacancies (employer_id, title, salary_from, salary_to, currency, alternate_url)
            VALUES (%s, %s, %s, %s, %s, %s);
        """

        cur.executemany(insert_vac_query, vacancies)

        # 4. Финализация
        conn.commit()
        print("✅ Тестовые данные успешно добавлены!")

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ Произошла ошибка: {e}")

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    main()

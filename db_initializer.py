import psycopg2
from config import DB_HOST
from config import DB_NAME
from config import DB_PASSWORD
from config import DB_PORT
from config import DB_USER


def create_database() -> None:
    """Создаёт базу данных, только если её ещё нет."""
    # Подключаемся к системной базе postgres
    conn = psycopg2.connect(dbname="postgres", user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    conn.autocommit = True  # CREATE DATABASE нельзя делать в транзакции

    with conn.cursor() as cur:
        # Проверяем, существует ли база
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (DB_NAME,))
        exists = cur.fetchone()

        if not exists:
            cur.execute(f"CREATE DATABASE {DB_NAME} OWNER {DB_USER};")
            print(f"✅ База данных {DB_NAME} создана.")
        else:
            print(f"ℹ️ База данных {DB_NAME} уже существует, пропускаем создание.")

    conn.close()


def create_tables() -> None:
    """Создаёт таблицы, если их нет. Не удаляет существующие."""
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    with conn.cursor() as cur:
        # УБРАЛИ DROP! Теперь таблицы создаются только если их вообще нет
        cur.execute("""
            CREATE TABLE IF NOT EXISTS employers (
                id SERIAL PRIMARY KEY,
                hh_id BIGINT NOT NULL UNIQUE,
                name VARCHAR(255) NOT NULL,
                url TEXT,
                alternate_url TEXT
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS vacancies (
                id SERIAL PRIMARY KEY,
                employer_id INT NOT NULL REFERENCES employers(id) ON DELETE CASCADE,
                title VARCHAR(255) NOT NULL,
                salary_from NUMERIC,
                salary_to NUMERIC,
                currency VARCHAR(10),
                alternate_url TEXT
            );
        """)

    conn.commit()
    conn.close()
    print("✅ Таблицы проверены/созданы, данные сохранены.")

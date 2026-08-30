import psycopg2
from config import DB_HOST
from config import DB_NAME
from config import DB_PASSWORD
from config import DB_PORT
from config import DB_USER

try:
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()

    # Правильный SQL: кавычки вокруг 'public' должны быть внутри строки Python
    cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public';")
    tables = [row[0] for row in cur.fetchall()]

    print("✅ Подключение к БД успешно!")
    print(f"Таблицы в базе: {tables}")

except Exception as e:
    print(f"❌ Ошибка: {e}")
finally:
    if "conn" in locals() and conn:
        conn.close()

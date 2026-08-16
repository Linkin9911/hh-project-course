import psycopg2

# Вставь сюда свои данные (пароль уже рабочий, мы его проверили)
DB_NAME = "hh_vacancies"
DB_USER = "postgres"
DB_PASSWORD = "Kesha040318"
DB_HOST = "localhost"
DB_PORT = 5432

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

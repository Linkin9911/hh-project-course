import psycopg2

# Вставь сюда свои данные из config.py
DB_NAME = "hh_vacancies"
DB_USER = "postgres"
DB_PASSWORD = "Kesha040318"
DB_HOST = "localhost"
DB_PORT = 5432

conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
cur = conn.cursor()

# 1. Проверка: что видит база по факту
cur.execute("""
    SELECT e.name AS company_name, v.title, v.salary_from, v.currency
    FROM vacancies v
    JOIN employers e ON v.employer_id = e.id;
""")
rows = cur.fetchall()
print("🔍 DEBUG: База реально видит", len(rows), "вакансий:")
for r in rows:
    print("-", r)

# 2. Проверка: как считает среднюю зарплату база
cur.execute("SELECT AVG(salary_from) FROM vacancies;")
avg = cur.fetchone()[0]
print("\n💵 DEBUG: Средняя зарплата (база):", avg)

conn.close()

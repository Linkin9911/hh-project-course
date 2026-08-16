import psycopg2

DB_NAME = "hh_vacancies"
DB_USER = "postgres"
DB_PASSWORD = "Kesha040318"
DB_HOST = "localhost"
DB_PORT = 5432

try:
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM employers;")
    employers_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM vacancies;")
    vacancies_count = cur.fetchone()[0]

    print(f"🏢 Работодателей: {employers_count}")
    print(f"💼 Вакансий: {vacancies_count}")

    if vacancies_count > 0:
        print("\n📋 Примеры вакансий:")
        cur.execute("""
            SELECT e.name, v.title, v.salary_from, v.currency
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            LIMIT 5;
        """)
        for row in cur.fetchall():
            print(f"- {row[0]}: {row[1]} (от {row[2]} {row[3]})")

except Exception as e:
    print(f"❌ Ошибка: {e}")
finally:
    if "conn" in locals() and conn:
        conn.close()

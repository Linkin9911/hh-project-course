from typing import Any, Dict, List, Optional, Tuple
import psycopg2
from config import DB_HOST, DB_PASSWORD, DB_PORT, DB_USER, DB_NAME_DEV
from src.db_initializer import create_tables  # Импортируем функцию создания таблиц


class DBManager:
    def __init__(self, db_name: Optional[str] = None) -> None:
        name = db_name if db_name else DB_NAME_DEV

        self.conn = psycopg2.connect(
            dbname=name,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
        )

    def __del__(self) -> None:
        if hasattr(self, "conn") and self.conn:
            self.conn.close()

    def initialize_db(self) -> None:
        """
        Вызывает создание таблиц через функцию из db_initializer.
        Этот метод теперь ВНУТРИ класса, поэтому self работает корректно.
        """
        create_tables()

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        with self.conn.cursor() as cur:
            query = """
                SELECT e.name, COUNT(v.id) AS vacancy_count
                FROM employers e
                LEFT JOIN vacancies v ON e.id = v.employer_id
                GROUP BY e.id, e.name
                ORDER BY vacancy_count DESC;
            """
            cur.execute(query)
            return cur.fetchall()  # cast здесь не нужен, fetchall уже возвращает List[Tuple]

    def get_all_vacancies(self) -> List[Tuple[Any, ...]]:
        with self.conn.cursor() as cur:
            query = """
                SELECT e.name AS company_name,
                       v.title,
                       v.salary_from,
                       v.salary_to,
                       v.currency,
                       v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id;
            """
            cur.execute(query)
            return cur.fetchall()

    def get_avg_salary(self) -> float:
        with self.conn.cursor() as cur:
            query = "SELECT COALESCE(AVG(salary_from), 0) FROM vacancies WHERE salary_from IS NOT NULL;"
            cur.execute(query)

            row = cur.fetchone()
            return float(row[0]) if row and row[0] is not None else 0.0


    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        with self.conn.cursor() as cur:
            query_avg = "SELECT COALESCE(AVG(salary_from), 0) FROM vacancies WHERE salary_from IS NOT NULL;"
            cur.execute(query_avg)
            avg_row = cur.fetchone()
            if not avg_row or avg_row[0] is None:
                return []
            avg_salary = float(avg_row[0])

            query = """
                SELECT e.name, v.title, v.salary_from, v.currency, v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id
                WHERE v.salary_from > %s;
            """
            cur.execute(query, (avg_salary,))
            rows = cur.fetchall()

            columns = ["company", "title", "salary_from", "currency", "url"]
            return [dict(zip(columns, row)) for row in rows]

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        search_term = f"%{keyword}%"
        with self.conn.cursor() as cur:
            query = """
                SELECT e.name, v.title, v.salary_from, v.salary_to, v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.id
                WHERE v.title ILIKE %s;
            """
            cur.execute(query, (search_term,))

            if not cur.description:
                return []

            columns = [desc.name for desc in cur.description]
            rows = cur.fetchall()
            return [dict(zip(columns, row)) for row in rows]

    def insert_employer(self, hh_id: int, name: str, url: str, alternate_url: str) -> int:
        with self.conn:
            with self.conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO employers (hh_id, name, url, alternate_url)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (hh_id) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id;
                """, (hh_id, name, url, alternate_url))

                row = cur.fetchone()
                if not row:
                    raise RuntimeError(f"Не удалось получить ID для работодателя {name}")
                return row[0]

    def insert_vacancies(self, employer_id: int, vacancies_data: List[Dict[str, Any]]) -> None:
        with self.conn:
            with self.conn.cursor() as cur:
                query = """
                    INSERT INTO vacancies (
                        employer_id, title, salary_from, salary_to, currency, alternate_url
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING;
                """

                for vac in vacancies_data:
                    salary = vac.get("salary") or {}
                    s_from = salary.get("from")
                    s_to = salary.get("to")
                    curr = vac.get("currency")
                    alt_url = vac.get("alternate_url")
                    title = vac.get("name")

                    cur.execute(
                        query,
                        (employer_id, title, s_from, s_to, curr, alt_url),
                    )

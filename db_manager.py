from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from typing import cast

import psycopg2
from config import DB_HOST
from config import DB_NAME
from config import DB_PASSWORD
from config import DB_PORT
from config import DB_USER


class DBManager:
    """Класс для управления данными в базе данных PostgreSQL."""

    def __init__(self) -> None:
        self.conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
        )

    def __del__(self) -> None:
        if hasattr(self, "conn") and self.conn:
            self.conn.close()

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """
        Получает список всех компаний и количество вакансий у каждой компании.
        """
        with self.conn.cursor() as cur:
            query = """
                SELECT e.name, COUNT(v.id) AS vacancy_count
                FROM employers e
                LEFT JOIN vacancies v ON e.id = v.employer_id
                GROUP BY e.id, e.name
                ORDER BY vacancy_count DESC;
            """
            cur.execute(query)
            # Явно говорим mypy, что результат имеет нужный тип
            return cast(List[Tuple[str, int]], cur.fetchall())

    def get_all_vacancies(self) -> List[Tuple[Any, ...]]:
        """Возвращает список всех вакансий с названием компании."""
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
            # Здесь оставляем Any, так как типы могут быть смешанными (None, int, str)
            return cast(List[Tuple[Any, ...]], cur.fetchall())

    def get_avg_salary(self) -> Optional[float]:
        """Возвращает среднюю зарплату по полю salary_from."""
        with self.conn.cursor() as cur:
            query = "SELECT AVG(salary_from) FROM vacancies;"
            cur.execute(query)
            result = cur.fetchone()
        if result is None or result is None:
            return None
        return float(result)

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """Возвращает вакансии, где salary_from выше среднего."""
        with self.conn.cursor() as cur:
            query_avg = "SELECT AVG(salary_from) FROM vacancies;"
            cur.execute(query_avg)
            avg_row = cur.fetchone()
            if avg_row is None or avg_row is None:
                return []
            avg_salary = avg_row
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
        """Получает список вакансий по ключевому слову."""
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
            columns = [desc for desc in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]

    def insert_employer(self, hh_id: int, name: str, url: str, alternate_url: str) -> Optional[int]:
        """Вставляет работодателя и возвращает его ID в БД."""
        with self.conn:
            with self.conn.cursor() as cur:
                query = """
                    INSERT INTO employers (hh_id, name, url, alternate_url)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (hh_id) DO UPDATE SET name = EXCLUDED.name
                    RETURNING id;
                """
                cur.execute(query, (hh_id, name, url, alternate_url))
                result = cur.fetchone()
                return result if result else None

    def insert_vacancies(self, employer_id: int, vacancies_data: List[Dict[str, Any]]) -> None:
        """Вставляет список вакансий для конкретного работодателя."""
        with self.conn:
            with self.conn.cursor() as cur:
                query = """
                    INSERT INTO vacancies (
                        hh_id, employer_id, title, salary_from, salary_to,
                        salary_currency, url, alternate_url, published_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (hh_id) DO NOTHING;
                """
                for vac in vacancies_data:
                    salary = vac.get("salary") or {}
                    salary_from = salary.get("from")
                    salary_to = salary.get("to")
                    salary_currency = salary.get("currency")
                    cur.execute(
                        query,
                        (
                            vac["id"],
                            employer_id,
                            vac["name"],
                            salary_from,
                            salary_to,
                            salary_currency,
                            vac.get("url"),
                            vac.get("alternate_url"),
                            vac.get("published_at"),
                        ),
                    )

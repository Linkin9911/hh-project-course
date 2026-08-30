from src.db_initializer import create_tables, create_database

from config import DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER
import psycopg2
from src.db_manager import DBManager



def test_db_initializer_smoke():
    """Просто проверяем, что функции инициализации запускаются без ошибок."""
    # create_database() можно не вызывать, если база уже есть, чтобы не спамить в консоль
    create_tables()

    # Дополнительно: проверим, что подключение к существующей БД работает
    conn = psycopg2.connect(
        dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD,
        host=DB_HOST, port=DB_PORT
    )
    with conn.cursor() as cur:
        cur.execute("SELECT 1;")
        assert cur.fetchone() == (1,)
    conn.close()


def test_tables_exist_after_init():
    # Теперь мы можем создать объект и вызвать метод, который мы только что добавили
    db = DBManager()
    db.initialize_db()  # Это вызовет create_tables() внутри

    # Дальше твоя логика проверки существования таблиц...
    with db.conn.cursor() as cur:
        cur.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name IN ('employers', 'vacancies');
        """)
        # Получаем просто имена таблиц (строки), а не кортежи
        tables = [row[0] for row in cur.fetchall()]

    assert 'employers' in tables
    assert 'vacancies' in tables



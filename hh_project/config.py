import os

from dotenv import load_dotenv

load_dotenv()

# config.py

# Для работы программы (main.py)
DB_NAME_DEV = "hh_vacancies"

# Для тестов (pytest)
DB_NAME_TEST = "hh_vacancies_test"


# Получаем значения
DB_HOST = os.getenv("HH_DB_HOST", "localhost")
DB_PORT = int(os.getenv("HH_DB_PORT", "5432"))
DB_NAME = os.getenv("HH_DB_NAME", "hh_vacancies")
DB_USER = os.getenv("HH_DB_USER", "postgres")
DB_PASSWORD = os.getenv("HH_DB_PASSWORD")

# --- ДОБАВЛЯЕМ ПРОВЕРКИ ДЛЯ MYPY ---
assert DB_HOST is not None, "Переменная HH_DB_HOST не найдена в .env"
assert DB_NAME is not None, "Переменная HH_DB_NAME не найдена в .env"
assert DB_USER is not None, "Переменная HH_DB_USER не найдена в .env"
# Пароль может быть None, если его не задали, но connect тогда сам упадет с ошибкой аутентификации
# Если хочешь жесткую проверку и для пароля, раскомментируй строку ниже:
# assert DB_PASSWORD is not None, "Переменная HH_DB_PASSWORD не найдена в .env"

print("✅ Конфигурация успешно загружена!")

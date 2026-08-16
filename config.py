import os

DB_NAME: str = os.getenv("HH_DB_NAME", "hh_vacancies")
DB_USER: str = os.getenv("HH_DB_USER", "postgres")
DB_PASSWORD: str = os.getenv("HH_DB_PASSWORD", "Kesha040318")
DB_HOST: str = os.getenv("HH_DB_HOST", "localhost")
DB_PORT: int = int(os.getenv("HH_DB_PORT", "5432"))

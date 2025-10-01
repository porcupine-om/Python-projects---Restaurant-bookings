import os
import inspect
from contextlib import contextmanager
from typing import Any, Optional, Sequence, Type, Union
from datetime import datetime, date, time

import psycopg2
from dotenv import load_dotenv


load_dotenv(dotenv_path=".env")


class PostgresDriver:
    def __init__(self,
                 host: Optional[str] = None,
                 port: Optional[str] = None,
                 dbname: Optional[str] = None,
                 user: Optional[str] = None,
                 password: Optional[str] = None) -> None:
        self.host = host or os.getenv("HOST", "localhost")
        self.port = port or os.getenv("PORT", "5432")
        self.dbname = dbname or os.getenv("NAME")
        self.user = user or os.getenv("USER")
        self.password = password or os.getenv("PASSWORD")

        if not all([self.dbname, self.user, self.password]):
            missing = [k for k, v in {"NAME": self.dbname, "USER": self.user, "PASSWORD": self.password}.items() if not v]
            raise ValueError(f"Missing required connection parameters: {', '.join(missing)}")

    @contextmanager
    def _connect(self):
        conn = psycopg2.connect(
            host=self.host,
            port=self.port,
            dbname=self.dbname,
            user=self.user,
            password=self.password,
        )
        try:
            yield conn
        finally:
            conn.close()

    def ping(self) -> bool:
        try:
            with self._connect() as conn, conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        except Exception:
            return False

    # Low-level helpers
    def execute(self, sql: str, params: Optional[Sequence[Any]] = None) -> None:
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            conn.commit()


    def create_table_from_model(self, model_class: Type) -> None:
        """
        Создает таблицу в базе данных на основе Python модели.
        
        Args:
            model_class: Класс модели (например, User, Table, Booking)
        """
        # Получаем имя класса для имени таблицы
        table_name = model_class.__name__.lower()
        
        # Исправляем зарезервированные слова PostgreSQL
        reserved_words = {
            'user': 'users',
            'table': 'tables',
            'order': 'orders',
            'group': 'groups'
        }
        table_name = reserved_words.get(table_name, table_name)
        
        # Получаем сигнатуру __init__ метода
        init_signature = inspect.signature(model_class.__init__)
        
        # Собираем поля для SQL
        columns = []
        
        # Обрабатываем каждый параметр __init__
        for param_name, param in init_signature.parameters.items():
            if param_name == 'self':
                continue
                
            # Определяем тип поля
            field_type = self._get_sql_type(param.annotation, param_name)
            
            # Определяем ограничения
            constraints = []
            
            # ID поле - первичный ключ
            if param_name.endswith('_id') and param_name != 'user_id' and param_name != 'table_id':
                # Для основных ID полей используем SERIAL PRIMARY KEY
                field_type = 'SERIAL'
                constraints.append('PRIMARY KEY')
            elif param_name == 'id':
                # Для основного ID поля
                field_type = 'SERIAL'
                constraints.append('PRIMARY KEY')
            elif param_name in ['user_id', 'table_id']:
                # Для основных ID полей используем SERIAL PRIMARY KEY
                if param_name == 'user_id' and table_name == 'users':
                    field_type = 'SERIAL'
                    constraints.append('PRIMARY KEY')
                elif param_name == 'table_id' and table_name == 'tables':
                    field_type = 'SERIAL'
                    constraints.append('PRIMARY KEY')
                else:
                    # Для внешних ключей просто INTEGER
                    constraints.append('NOT NULL')
            elif param_name in ['first_name', 'last_name', 'phone_number', 'location', 'table_number']:
                constraints.append('NOT NULL')
            elif param_name in ['email', 'description', 'special_requests']:
                constraints.append('NULL')
            elif param_name in ['created_at', 'updated_at']:
                constraints.append('DEFAULT NOW()')
            elif param_name in ['booking_date']:
                constraints.append('NOT NULL')
            elif param_name in ['booking_time']:
                constraints.append('NOT NULL')
            elif param_name in ['guests_count', 'seats_count', 'duration_hours']:
                constraints.append('NOT NULL')
            elif param_name in ['is_smoking_allowed']:
                constraints.append('DEFAULT FALSE')
            elif param_name in ['status']:
                constraints.append('DEFAULT \'available\'')
            
            # Собираем определение колонки
            column_def = f"{param_name} {field_type}"
            if constraints:
                column_def += " " + " ".join(constraints)
            
            columns.append(column_def)
        
        # Создаем SQL запрос
        sql = f"CREATE TABLE IF NOT EXISTS {table_name} (\n"
        sql += ",\n".join(f"    {col}" for col in columns)
        
        # Добавляем внешние ключи для связей
        if table_name == 'booking':
            sql += ",\n    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE"
            sql += ",\n    FOREIGN KEY (table_id) REFERENCES tables(table_id) ON DELETE CASCADE"
        
        sql += "\n)"
        
        
        self.execute(sql)
    
    def _get_sql_type(self, annotation: Any, param_name: str) -> str:
        """
        Определяет SQL тип на основе аннотации типа Python.
        
        Args:
            annotation: Аннотация типа из Python
            param_name: Имя параметра
            
        Returns:
            str: SQL тип
        """
        # Обработка Optional типов
        if hasattr(annotation, '__origin__') and annotation.__origin__ is type(None):
            # Это Optional[SomeType] - берем внутренний тип
            if hasattr(annotation, '__args__'):
                inner_type = annotation.__args__[0]
                return self._get_sql_type(inner_type, param_name)
        
        # Обработка Union типов (включая Optional)
        if hasattr(annotation, '__origin__') and annotation.__origin__ is type(Union):
            # Берем первый не-None тип
            for arg in annotation.__args__:
                if arg is not type(None):
                    return self._get_sql_type(arg, param_name)
        
        # Базовые типы
        if annotation == str or annotation == Optional[str]:
            return 'TEXT'
        elif annotation == int or annotation == Optional[int]:
            return 'INTEGER'
        elif annotation == float or annotation == Optional[float]:
            return 'NUMERIC'
        elif annotation == bool or annotation == Optional[bool]:
            return 'BOOLEAN'
        elif annotation == datetime or annotation == Optional[datetime]:
            return 'TIMESTAMP'
        elif annotation == date or annotation == Optional[date]:
            return 'DATE'
        elif annotation == time or annotation == Optional[time]:
            return 'TIME'
        else:
            # По умолчанию для неизвестных типов
            if param_name.endswith('_id'):
                return 'INTEGER'
            elif 'status' in param_name.lower():
                return 'TEXT'
            else:
                return 'TEXT'



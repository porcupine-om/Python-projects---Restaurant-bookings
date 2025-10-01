"""
Backend модуль для системы бронирования столов в ресторане.
Содержит логику для работы с базой данных и создания таблиц.
"""

from datetime import datetime, date, time
from typing import Optional, List, Dict, Any
from postgres_driver import PostgresDriver
from models.user import User
from models.tables import Table, TableStatus
from models.booking import Booking, BookingStatus


def drop_tables():
    """
    Удаляет все таблицы системы бронирования.
    """
    try:
        db = PostgresDriver()
        print("Удаление существующих таблиц...")
        
        # Удаляем таблицы в правильном порядке (сначала зависимые)
        tables_to_drop = ['booking', 'tables', 'users']
        for table in tables_to_drop:
            try:
                db.execute(f"DROP TABLE IF EXISTS {table} CASCADE")
                print(f"✓ Таблица {table} удалена")
            except Exception as e:
                print(f"⚠️ Не удалось удалить таблицу {table}: {e}")
        
        print("✓ Все таблицы удалены!")
        
    except Exception as e:
        print(f"❌ Ошибка при удалении таблиц: {e}")
        raise


def create_tables():
    """
    Создает все необходимые таблицы в базе данных на основе Python моделей.
    Использует метод create_table_from_model для каждой модели.
    """
    try:
        # Сначала удаляем существующие таблицы
        drop_tables()
        
        # Создаем экземпляр драйвера
        db = PostgresDriver()
        print("Подключение к базе данных установлено...")
        
        # Проверяем подключение
        if not db.ping():
            raise ConnectionError("Не удалось подключиться к базе данных")
        
        print("✓ Подключение к базе данных успешно!")
        
        # Создаем таблицу пользователей
        print("Создание таблицы users...")
        db.create_table_from_model(User)
        print("✓ Таблица users создана успешно!")
        
        # Создаем таблицу столов
        print("Создание таблицы table...")
        db.create_table_from_model(Table)
        print("✓ Таблица table создана успешно!")
        
        # Создаем таблицу бронирований
        print("Создание таблицы booking...")
        db.create_table_from_model(Booking)
        print("✓ Таблица booking создана успешно!")
        
        print("\n🎉 Все таблицы успешно созданы!")
        print("Структура базы данных готова для работы системы бронирования.")
        
    except Exception as e:
        print(f"❌ Ошибка при создании таблиц: {e}")
        raise


def main():
    """
    Основная функция для инициализации системы бронирования.
    """
    print("🚀 Инициализация системы бронирования столов...")
    print("=" * 50)
    
    try:
        create_tables()
        print("\n✅ Система бронирования готова к работе!")
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("Проверьте настройки подключения к базе данных.")
        return False
    
    return True


# ============================================================================
# CRUD ОПЕРАЦИИ ДЛЯ МОДЕЛИ USER
# ============================================================================

def create_user(first_name: str, last_name: str, phone_number: str, email: Optional[str] = None) -> int:
    """
    Создает нового пользователя в базе данных.
    
    Args:
        first_name: Имя пользователя
        last_name: Фамилия пользователя
        phone_number: Номер телефона
        email: Email пользователя (необязательно)
        
    Returns:
        int: ID созданного пользователя
    """
    db = PostgresDriver()
    sql = "INSERT INTO users (first_name, last_name, phone_number, email) VALUES (%s, %s, %s, %s) RETURNING user_id"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (first_name, last_name, phone_number, email))
        user_id = cur.fetchone()[0]
        conn.commit()
        return user_id


def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    """
    Получает пользователя по ID.
    
    Args:
        user_id: ID пользователя
        
    Returns:
        Dict с данными пользователя или None если не найден
    """
    db = PostgresDriver()
    sql = "SELECT user_id, first_name, last_name, phone_number, email FROM users WHERE user_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (user_id,))
        row = cur.fetchone()
        if row:
            return {
                'user_id': row[0],
                'first_name': row[1],
                'last_name': row[2],
                'phone_number': row[3],
                'email': row[4]
            }
        return None


def get_all_users(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    """
    Получает список всех пользователей.
    
    Args:
        limit: Максимальное количество записей
        offset: Смещение для пагинации
        
    Returns:
        List с данными пользователей
    """
    db = PostgresDriver()
    sql = "SELECT user_id, first_name, last_name, phone_number, email FROM users ORDER BY user_id LIMIT %s OFFSET %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (limit, offset))
        rows = cur.fetchall()
        return [
            {
                'user_id': row[0],
                'first_name': row[1],
                'last_name': row[2],
                'phone_number': row[3],
                'email': row[4]
            }
            for row in rows
        ]


def update_user(user_id: int, first_name: Optional[str] = None, last_name: Optional[str] = None, 
                phone_number: Optional[str] = None, email: Optional[str] = None) -> bool:
    """
    Обновляет данные пользователя.
    
    Args:
        user_id: ID пользователя
        first_name: Новое имя (необязательно)
        last_name: Новая фамилия (необязательно)
        phone_number: Новый номер телефона (необязательно)
        email: Новый email (необязательно)
        
    Returns:
        bool: True если обновление прошло успешно
    """
    db = PostgresDriver()
    sets = []
    params = []
    
    if first_name is not None:
        sets.append("first_name = %s")
        params.append(first_name)
    if last_name is not None:
        sets.append("last_name = %s")
        params.append(last_name)
    if phone_number is not None:
        sets.append("phone_number = %s")
        params.append(phone_number)
    if email is not None:
        sets.append("email = %s")
        params.append(email)
    
    if not sets:
        return False
    
    params.append(user_id)
    
    sql = f"UPDATE users SET {', '.join(sets)} WHERE user_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, tuple(params))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


def delete_user(user_id: int) -> bool:
    """
    Удаляет пользователя по ID.
    
    Args:
        user_id: ID пользователя
        
    Returns:
        bool: True если удаление прошло успешно
    """
    db = PostgresDriver()
    sql = "DELETE FROM users WHERE user_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (user_id,))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


# ============================================================================
# CRUD ОПЕРАЦИИ ДЛЯ МОДЕЛИ TABLE
# ============================================================================

def create_table(table_number: int, seats_count: int, location: str, 
                 is_smoking_allowed: bool = False, status: TableStatus = TableStatus.AVAILABLE,
                 description: Optional[str] = None) -> int:
    """
    Создает новый стол в базе данных.
    
    Args:
        table_number: Номер стола
        seats_count: Количество мест
        location: Расположение стола
        is_smoking_allowed: Разрешено ли курение
        status: Статус стола
        description: Описание стола
        
    Returns:
        int: ID созданного стола
    """
    db = PostgresDriver()
    sql = "INSERT INTO tables (table_number, seats_count, location, is_smoking_allowed, status, description) VALUES (%s, %s, %s, %s, %s, %s) RETURNING table_id"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (table_number, seats_count, location, is_smoking_allowed, status.value, description))
        table_id = cur.fetchone()[0]
        conn.commit()
        return table_id


def get_table(table_id: int) -> Optional[Dict[str, Any]]:
    """
    Получает стол по ID.
    
    Args:
        table_id: ID стола
        
    Returns:
        Dict с данными стола или None если не найден
    """
    db = PostgresDriver()
    sql = "SELECT table_id, table_number, seats_count, location, is_smoking_allowed, status, description FROM tables WHERE table_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (table_id,))
        row = cur.fetchone()
        if row:
            return {
                'table_id': row[0],
                'table_number': row[1],
                'seats_count': row[2],
                'location': row[3],
                'is_smoking_allowed': row[4],
                'status': row[5],
                'description': row[6]
            }
        return None


def get_all_tables(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    """
    Получает список всех столов.
    
    Args:
        limit: Максимальное количество записей
        offset: Смещение для пагинации
        
    Returns:
        List с данными столов
    """
    db = PostgresDriver()
    sql = "SELECT table_id, table_number, seats_count, location, is_smoking_allowed, status, description FROM tables ORDER BY table_id LIMIT %s OFFSET %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (limit, offset))
        rows = cur.fetchall()
        return [
            {
                'table_id': row[0],
                'table_number': row[1],
                'seats_count': row[2],
                'location': row[3],
                'is_smoking_allowed': row[4],
                'status': row[5],
                'description': row[6]
            }
            for row in rows
        ]


def get_available_tables(guests_count: int = None) -> List[Dict[str, Any]]:
    """
    Получает список доступных столов.
    
    Args:
        guests_count: Количество гостей (фильтр по вместимости)
        
    Returns:
        List с данными доступных столов
    """
    db = PostgresDriver()
    if guests_count:
        sql = "SELECT table_id, table_number, seats_count, location, is_smoking_allowed, status, description FROM tables WHERE status = 'available' AND seats_count >= %s ORDER BY seats_count"
        with db._connect() as conn, conn.cursor() as cur:
            cur.execute(sql, (guests_count,))
            rows = cur.fetchall()
    else:
        sql = "SELECT table_id, table_number, seats_count, location, is_smoking_allowed, status, description FROM tables WHERE status = 'available' ORDER BY table_number"
        with db._connect() as conn, conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
    
    return [
        {
            'table_id': row[0],
            'table_number': row[1],
            'seats_count': row[2],
            'location': row[3],
            'is_smoking_allowed': row[4],
            'status': row[5],
            'description': row[6]
        }
        for row in rows
    ]


def update_table(table_id: int, table_number: Optional[int] = None, seats_count: Optional[int] = None,
                 location: Optional[str] = None, is_smoking_allowed: Optional[bool] = None,
                 status: Optional[TableStatus] = None, description: Optional[str] = None) -> bool:
    """
    Обновляет данные стола.
    
    Args:
        table_id: ID стола
        table_number: Новый номер стола (необязательно)
        seats_count: Новое количество мест (необязательно)
        location: Новое расположение (необязательно)
        is_smoking_allowed: Новая политика курения (необязательно)
        status: Новый статус (необязательно)
        description: Новое описание (необязательно)
        
    Returns:
        bool: True если обновление прошло успешно
    """
    db = PostgresDriver()
    sets = []
    params = []
    
    if table_number is not None:
        sets.append("table_number = %s")
        params.append(table_number)
    if seats_count is not None:
        sets.append("seats_count = %s")
        params.append(seats_count)
    if location is not None:
        sets.append("location = %s")
        params.append(location)
    if is_smoking_allowed is not None:
        sets.append("is_smoking_allowed = %s")
        params.append(is_smoking_allowed)
    if status is not None:
        sets.append("status = %s")
        params.append(status.value)
    if description is not None:
        sets.append("description = %s")
        params.append(description)
    
    if not sets:
        return False
    
    params.append(table_id)
    
    sql = f"UPDATE tables SET {', '.join(sets)} WHERE table_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, tuple(params))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


def delete_table(table_id: int) -> bool:
    """
    Удаляет стол по ID.
    
    Args:
        table_id: ID стола
        
    Returns:
        bool: True если удаление прошло успешно
    """
    db = PostgresDriver()
    sql = "DELETE FROM tables WHERE table_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (table_id,))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


# ============================================================================
# CRUD ОПЕРАЦИИ ДЛЯ МОДЕЛИ BOOKING
# ============================================================================

def create_booking(user_id: int, table_id: int, booking_date: date, booking_time: time,
                   guests_count: int, status: BookingStatus = BookingStatus.PENDING,
                   special_requests: Optional[str] = None, duration_hours: int = 2) -> int:
    """
    Создает новое бронирование.
    
    Args:
        user_id: ID пользователя
        table_id: ID стола
        booking_date: Дата бронирования
        booking_time: Время бронирования
        guests_count: Количество гостей
        status: Статус бронирования
        special_requests: Особые пожелания
        duration_hours: Продолжительность в часах
        
    Returns:
        int: ID созданного бронирования
    """
    db = PostgresDriver()
    sql = "INSERT INTO booking (user_id, table_id, booking_date, booking_time, guests_count, status, special_requests, duration_hours) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING booking_id"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (user_id, table_id, booking_date, booking_time, guests_count, status.value, special_requests, duration_hours))
        booking_id = cur.fetchone()[0]
        conn.commit()
        return booking_id


def get_booking(booking_id: int) -> Optional[Dict[str, Any]]:
    """
    Получает бронирование по ID.
    
    Args:
        booking_id: ID бронирования
        
    Returns:
        Dict с данными бронирования или None если не найдено
    """
    db = PostgresDriver()
    sql = "SELECT booking_id, user_id, table_id, booking_date, booking_time, guests_count, status, special_requests, duration_hours FROM booking WHERE booking_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (booking_id,))
        row = cur.fetchone()
        if row:
            return {
                'booking_id': row[0],
                'user_id': row[1],
                'table_id': row[2],
                'booking_date': row[3],
                'booking_time': row[4],
                'guests_count': row[5],
                'status': row[6],
                'special_requests': row[7],
                'duration_hours': row[8]
            }
        return None


def get_all_bookings(limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
    """
    Получает список всех бронирований.
    
    Args:
        limit: Максимальное количество записей
        offset: Смещение для пагинации
        
    Returns:
        List с данными бронирований
    """
    db = PostgresDriver()
    sql = "SELECT booking_id, user_id, table_id, booking_date, booking_time, guests_count, status, special_requests, duration_hours FROM booking ORDER BY booking_date, booking_time LIMIT %s OFFSET %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (limit, offset))
        rows = cur.fetchall()
        return [
            {
                'booking_id': row[0],
                'user_id': row[1],
                'table_id': row[2],
                'booking_date': row[3],
                'booking_time': row[4],
                'guests_count': row[5],
                'status': row[6],
                'special_requests': row[7],
                'duration_hours': row[8],
                
            }
            for row in rows
        ]


def get_bookings_by_user(user_id: int) -> List[Dict[str, Any]]:
    """
    Получает все бронирования пользователя.
    
    Args:
        user_id: ID пользователя
        
    Returns:
        List с данными бронирований пользователя
    """
    db = PostgresDriver()
    sql = "SELECT booking_id, user_id, table_id, booking_date, booking_time, guests_count, status, special_requests, duration_hours FROM booking WHERE user_id = %s ORDER BY booking_date, booking_time"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (user_id,))
        rows = cur.fetchall()
        return [
            {
                'booking_id': row[0],
                'user_id': row[1],
                'table_id': row[2],
                'booking_date': row[3],
                'booking_time': row[4],
                'guests_count': row[5],
                'status': row[6],
                'special_requests': row[7],
                'duration_hours': row[8],
                
            }
            for row in rows
        ]


def get_bookings_by_table(table_id: int) -> List[Dict[str, Any]]:
    """
    Получает все бронирования стола.
    
    Args:
        table_id: ID стола
        
    Returns:
        List с данными бронирований стола
    """
    db = PostgresDriver()
    sql = "SELECT booking_id, user_id, table_id, booking_date, booking_time, guests_count, status, special_requests, duration_hours FROM booking WHERE table_id = %s ORDER BY booking_date, booking_time"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (table_id,))
        rows = cur.fetchall()
        return [
            {
                'booking_id': row[0],
                'user_id': row[1],
                'table_id': row[2],
                'booking_date': row[3],
                'booking_time': row[4],
                'guests_count': row[5],
                'status': row[6],
                'special_requests': row[7],
                'duration_hours': row[8],
                
            }
            for row in rows
        ]


def update_booking(booking_id: int, user_id: Optional[int] = None, table_id: Optional[int] = None,
                   booking_date: Optional[date] = None, booking_time: Optional[time] = None,
                   guests_count: Optional[int] = None, status: Optional[BookingStatus] = None,
                   special_requests: Optional[str] = None, duration_hours: Optional[int] = None) -> bool:
    """
    Обновляет данные бронирования.
    
    Args:
        booking_id: ID бронирования
        user_id: Новый ID пользователя (необязательно)
        table_id: Новый ID стола (необязательно)
        booking_date: Новая дата (необязательно)
        booking_time: Новое время (необязательно)
        guests_count: Новое количество гостей (необязательно)
        status: Новый статус (необязательно)
        special_requests: Новые особые пожелания (необязательно)
        duration_hours: Новая продолжительность (необязательно)
        
    Returns:
        bool: True если обновление прошло успешно
    """
    db = PostgresDriver()
    sets = []
    params = []
    
    if user_id is not None:
        sets.append("user_id = %s")
        params.append(user_id)
    if table_id is not None:
        sets.append("table_id = %s")
        params.append(table_id)
    if booking_date is not None:
        sets.append("booking_date = %s")
        params.append(booking_date)
    if booking_time is not None:
        sets.append("booking_time = %s")
        params.append(booking_time)
    if guests_count is not None:
        sets.append("guests_count = %s")
        params.append(guests_count)
    if status is not None:
        sets.append("status = %s")
        params.append(status.value)
    if special_requests is not None:
        sets.append("special_requests = %s")
        params.append(special_requests)
    if duration_hours is not None:
        sets.append("duration_hours = %s")
        params.append(duration_hours)
    
    if not sets:
        return False
    
    params.append(booking_id)
    
    sql = f"UPDATE booking SET {', '.join(sets)} WHERE booking_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, tuple(params))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


def delete_booking(booking_id: int) -> bool:
    """
    Удаляет бронирование по ID.
    
    Args:
        booking_id: ID бронирования
        
    Returns:
        bool: True если удаление прошло успешно
    """
    db = PostgresDriver()
    sql = "DELETE FROM booking WHERE booking_id = %s"
    with db._connect() as conn, conn.cursor() as cur:
        cur.execute(sql, (booking_id,))
        affected = cur.rowcount
        conn.commit()
        return affected > 0


if __name__ == "__main__":
    main()

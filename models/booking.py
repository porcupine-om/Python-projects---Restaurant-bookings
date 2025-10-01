from datetime import datetime, date, time
from typing import Optional
from enum import Enum


class BookingStatus(Enum):
    """Статусы бронирования."""
    CONFIRMED = "confirmed"      # Подтверждено
    PENDING = "pending"          # Ожидает подтверждения
    CANCELLED = "cancelled"      # Отменено
    COMPLETED = "completed"       # Завершено


class Booking:
    """
    Модель бронирования стола в ресторане.
    Содержит информацию о бронировании, связях с пользователем и столом.
    """
    
    def __init__(self, user_id: int, table_id: int, booking_date: date, 
                 booking_time: time, guests_count: int, 
                 status: BookingStatus = BookingStatus.PENDING,
                 booking_id: Optional[int] = None, 
                 special_requests: Optional[str] = None,
                 duration_hours: int = 2):
        """
        Инициализация бронирования.
        
        Args:
            user_id (int): ID пользователя, делающего бронирование
            table_id (int): ID стола для бронирования
            booking_date (date): Дата бронирования
            booking_time (time): Время бронирования
            guests_count (int): Количество гостей
            status (BookingStatus): Статус бронирования
            booking_id (Optional[int]): Уникальный идентификатор бронирования
            special_requests (Optional[str]): Особые пожелания
            duration_hours (int): Продолжительность бронирования в часах
        """
        self.booking_id = booking_id
        self.user_id = user_id
        self.table_id = table_id
        self.booking_date = booking_date
        self.booking_time = booking_time
        self.guests_count = guests_count
        self.status = status
        self.special_requests = special_requests
        self.duration_hours = duration_hours
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def update_status(self, new_status: BookingStatus) -> None:
        """
        Обновляет статус бронирования.
        
        Args:
            new_status (BookingStatus): Новый статус бронирования
        """
        self.status = new_status
        self.updated_at = datetime.now()
    
    def update_guests_count(self, new_guests_count: int) -> None:
        """
        Обновляет количество гостей.
        
        Args:
            new_guests_count (int): Новое количество гостей
        """
        if new_guests_count <= 0:
            raise ValueError("Количество гостей должно быть больше 0")
        self.guests_count = new_guests_count
        self.updated_at = datetime.now()
    
    def update_booking_datetime(self, new_date: date, new_time: time) -> None:
        """
        Обновляет дату и время бронирования.
        
        Args:
            new_date (date): Новая дата бронирования
            new_time (time): Новое время бронирования
        """
        self.booking_date = new_date
        self.booking_time = new_time
        self.updated_at = datetime.now()
    
    def update_special_requests(self, requests: Optional[str]) -> None:
        """
        Обновляет особые пожелания.
        
        Args:
            requests (Optional[str]): Новые особые пожелания
        """
        self.special_requests = requests
        self.updated_at = datetime.now()
    
    def update_duration(self, new_duration_hours: int) -> None:
        """
        Обновляет продолжительность бронирования.
        
        Args:
            new_duration_hours (int): Новая продолжительность в часах
        """
        if new_duration_hours <= 0:
            raise ValueError("Продолжительность должна быть больше 0 часов")
        self.duration_hours = new_duration_hours
        self.updated_at = datetime.now()
    
    def get_booking_datetime(self) -> datetime:
        """
        Возвращает полную дату и время бронирования как datetime объект.
        
        Returns:
            datetime: Дата и время бронирования
        """
        return datetime.combine(self.booking_date, self.booking_time)
    
    def get_end_time(self) -> time:
        """
        Возвращает время окончания бронирования.
        
        Returns:
            time: Время окончания бронирования
        """
        booking_datetime = self.get_booking_datetime()
        end_datetime = booking_datetime.replace(hour=booking_datetime.hour + self.duration_hours)
        return end_datetime.time()
    
    def is_active(self) -> bool:
        """
        Проверяет, активно ли бронирование (не отменено и не завершено).
        
        Returns:
            bool: True если бронирование активно, False в противном случае
        """
        return self.status in [BookingStatus.CONFIRMED, BookingStatus.PENDING]
    
    def is_confirmed(self) -> bool:
        """
        Проверяет, подтверждено ли бронирование.
        
        Returns:
            bool: True если бронирование подтверждено, False в противном случае
        """
        return self.status == BookingStatus.CONFIRMED
    
    def cancel(self) -> None:
        """
        Отменяет бронирование.
        """
        self.status = BookingStatus.CANCELLED
        self.updated_at = datetime.now()
    
    def confirm(self) -> None:
        """
        Подтверждает бронирование.
        """
        self.status = BookingStatus.CONFIRMED
        self.updated_at = datetime.now()
    
    def complete(self) -> None:
        """
        Отмечает бронирование как завершенное.
        """
        self.status = BookingStatus.COMPLETED
        self.updated_at = datetime.now()
    
    def to_dict(self) -> dict:
        """
        Преобразует объект бронирования в словарь.
        
        Returns:
            dict: Словарь с данными бронирования
        """
        return {
            'booking_id': self.booking_id,
            'user_id': self.user_id,
            'table_id': self.table_id,
            'booking_date': self.booking_date.isoformat(),
            'booking_time': self.booking_time.isoformat(),
            'guests_count': self.guests_count,
            'status': self.status.value,
            'special_requests': self.special_requests,
            'duration_hours': self.duration_hours,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __str__(self) -> str:
        """
        Строковое представление бронирования.
        
        Returns:
            str: Информация о бронировании
        """
        return (f"Бронирование #{self.booking_id} на {self.booking_date} "
                f"в {self.booking_time} для {self.guests_count} гостей "
                f"(статус: {self.status.value})")
    
    def __repr__(self) -> str:
        """
        Представление объекта для отладки.
        
        Returns:
            str: Детальная информация о бронировании
        """
        return (f"Booking(booking_id={self.booking_id}, user_id={self.user_id}, "
                f"table_id={self.table_id}, date={self.booking_date}, "
                f"time={self.booking_time}, guests={self.guests_count}, "
                f"status={self.status})")

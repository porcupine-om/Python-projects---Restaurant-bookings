from datetime import datetime
from typing import Optional
from enum import Enum


class TableStatus(Enum):
    """Статусы стола в ресторане."""
    AVAILABLE = "available"      # Доступен для бронирования
    RESERVED = "reserved"       # Забронирован


class Table:
    """
    Модель стола в ресторане для системы бронирования.
    Содержит информацию о характеристиках и статусе стола.
    """
    
    def __init__(self, table_number: int, seats_count: int, location: str, 
                 is_smoking_allowed: bool = False, status: TableStatus = TableStatus.AVAILABLE,
                 table_id: Optional[int] = None, description: Optional[str] = None):
        """
        Инициализация стола.
        
        Args:
            table_number (int): Номер стола в ресторане
            seats_count (int): Количество мест за столом
            location (str): Расположение стола (например, "у окна", "в центре зала")
            is_smoking_allowed (bool): Разрешено ли курение за столом
            status (TableStatus): Текущий статус стола
            table_id (Optional[int]): Уникальный идентификатор стола
            description (Optional[str]): Дополнительное описание стола
        """
        self.table_id = table_id
        self.table_number = table_number
        self.seats_count = seats_count
        self.location = location
        self.is_smoking_allowed = is_smoking_allowed
        self.status = status
        self.description = description
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def update_status(self, new_status: TableStatus) -> None:
        """
        Обновляет статус стола.
        
        Args:
            new_status (TableStatus): Новый статус стола
        """
        self.status = new_status
        self.updated_at = datetime.now()
    
    def update_seats_count(self, new_seats_count: int) -> None:
        """
        Обновляет количество мест за столом.
        
        Args:
            new_seats_count (int): Новое количество мест
        """
        if new_seats_count <= 0:
            raise ValueError("Количество мест должно быть больше 0")
        self.seats_count = new_seats_count
        self.updated_at = datetime.now()
    
    def update_location(self, new_location: str) -> None:
        """
        Обновляет расположение стола.
        
        Args:
            new_location (str): Новое расположение стола
        """
        self.location = new_location
        self.updated_at = datetime.now()
    
    def update_smoking_policy(self, is_smoking_allowed: bool) -> None:
        """
        Обновляет политику курения для стола.
        
        Args:
            is_smoking_allowed (bool): Разрешено ли курение
        """
        self.is_smoking_allowed = is_smoking_allowed
        self.updated_at = datetime.now()
    
    def is_available(self) -> bool:
        """
        Проверяет, доступен ли стол для бронирования.
        
        Returns:
            bool: True если стол доступен, False в противном случае
        """
        return self.status == TableStatus.AVAILABLE
    
    def can_accommodate(self, guests_count: int) -> bool:
        """
        Проверяет, может ли стол вместить указанное количество гостей.
        
        Args:
            guests_count (int): Количество гостей
            
        Returns:
            bool: True если стол может вместить гостей, False в противном случае
        """
        return self.is_available() and guests_count <= self.seats_count
    
    def get_smoking_info(self) -> str:
        """
        Возвращает информацию о политике курения для стола.
        
        Returns:
            str: Описание политики курения
        """
        return "Курящий" if self.is_smoking_allowed else "Некурящий"
    
    def to_dict(self) -> dict:
        """
        Преобразует объект стола в словарь.
        
        Returns:
            dict: Словарь с данными стола
        """
        return {
            'table_id': self.table_id,
            'table_number': self.table_number,
            'seats_count': self.seats_count,
            'location': self.location,
            'is_smoking_allowed': self.is_smoking_allowed,
            'status': self.status.value,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __str__(self) -> str:
        """
        Строковое представление стола.
        
        Returns:
            str: Информация о столе
        """
        return (f"Стол №{self.table_number} ({self.seats_count} мест, "
                f"{self.location}, {self.get_smoking_info()}, "
                f"статус: {self.status.value})")
    
    def __repr__(self) -> str:
        """
        Представление объекта для отладки.
        
        Returns:
            str: Детальная информация о столе
        """
        return (f"Table(table_id={self.table_id}, table_number={self.table_number}, "
                f"seats_count={self.seats_count}, location='{self.location}', "
                f"is_smoking_allowed={self.is_smoking_allowed}, status={self.status})")

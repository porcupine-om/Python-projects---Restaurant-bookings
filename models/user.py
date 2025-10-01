from datetime import datetime
from typing import Optional


class User:
    """
    Модель пользователя системы бронирования столов в ресторане.
    Содержит основную информацию о пользователе для создания бронирований.
    """
    
    def __init__(self, first_name: str, last_name: str, phone_number: str, 
                 email: Optional[str] = None, user_id: Optional[int] = None):
        """
        Инициализация пользователя.
        
        Args:
            first_name (str): Имя пользователя
            last_name (str): Фамилия пользователя
            phone_number (str): Номер телефона
            email (Optional[str]): Email пользователя (необязательно)
            user_id (Optional[int]): Уникальный идентификатор пользователя
        """
        self.user_id = user_id
        self.first_name = first_name
        self.last_name = last_name
        self.phone_number = phone_number
        self.email = email
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def get_full_name(self) -> str:
        """
        Возвращает полное имя пользователя.
        
        Returns:
            str: Полное имя в формате "Имя Фамилия"
        """
        return f"{self.first_name} {self.last_name}"
    
    def update_phone_number(self, new_phone: str) -> None:
        """
        Обновляет номер телефона пользователя.
        
        Args:
            new_phone (str): Новый номер телефона
        """
        self.phone_number = new_phone
        self.updated_at = datetime.now()
    
    def update_email(self, new_email: str) -> None:
        """
        Обновляет email пользователя.
        
        Args:
            new_email (str): Новый email
        """
        self.email = new_email
        self.updated_at = datetime.now()
    
    def update_name(self, first_name: str, last_name: str) -> None:
        """
        Обновляет имя и фамилию пользователя.
        
        Args:
            first_name (str): Новое имя
            last_name (str): Новая фамилия
        """
        self.first_name = first_name
        self.last_name = last_name
        self.updated_at = datetime.now()
    
    def to_dict(self) -> dict:
        """
        Преобразует объект пользователя в словарь.
        
        Returns:
            dict: Словарь с данными пользователя
        """
        return {
            'user_id': self.user_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone_number': self.phone_number,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __str__(self) -> str:
        """
        Строковое представление пользователя.
        
        Returns:
            str: Информация о пользователе
        """
        return f"User(id={self.user_id}, name='{self.get_full_name()}', phone='{self.phone_number}')"
    
    def __repr__(self) -> str:
        """
        Представление объекта для отладки.
        
        Returns:
            str: Детальная информация о пользователе
        """
        return (f"User(user_id={self.user_id}, first_name='{self.first_name}', "
                f"last_name='{self.last_name}', phone_number='{self.phone_number}', "
                f"email='{self.email}')")

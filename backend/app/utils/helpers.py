import logging
import os
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def get_env_var(var_name: str, default_value: str = None) -> str:
    """Получить переменную окружения с проверкой"""
    value = os.getenv(var_name, default_value)
    if value is None:
        logger.warning(f"Переменная окружения {var_name} не установлена")
    return value

def format_timestamp(timestamp: datetime) -> str:
    """Форматирование временной метки"""
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")

def safe_dict_get(dictionary: dict, key: str, default=None):
    """Безопасное получение значения из словаря"""
    try:
        return dictionary.get(key, default)
    except (AttributeError, TypeError):
        return default

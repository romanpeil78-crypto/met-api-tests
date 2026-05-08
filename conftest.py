"""Общие фикстуры pytest."""
import pytest

from utils.api_client import MetApiClient
from utils.logger import get_logger

logger = get_logger("met_api.tests")

@pytest.fixture(scope="session")
def api_client() -> MetApiClient:
    """Один клиент на всю сессию — повторное использование TCP-соединения."""
    logger.info("=== Старт сессии тестов Met Museum API ===")
    client = MetApiClient()
    yield client
    logger.info("=== Конец сессии тестов ===")

@pytest.fixture(scope="session")
def known_object_ids() -> dict[str, int]:
    """ID объектов, которые стабильно есть в коллекции.

    Использую только work-of-art в public domain — в фоновых проверках
    они меняются крайне редко.
    """
    return {
        "van_gogh_wheat_field": 436535,   # Van Gogh, Wheat Field with Cypresses
        "vermeer_young_woman": 437881,    # Vermeer, Young Woman with a Water Pitcher
        "monet_water_lilies": 437127,     # Monet, Bridge over a Pond of Water Lilies
        "renoir_madame": 437432,          # Renoir
        "japanese_quail": 45734,          # Kiyohara Yukinobu
    }

@pytest.fixture
def log_test_name(request) -> None:
    """Логирует начало и конец каждого теста."""
    logger.info(">>> Тест: %s", request.node.name)
    yield
    logger.info("<<< Тест %s завершён\n", request.node.name)
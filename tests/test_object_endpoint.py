"""Тесты эндпоинта `GET /objects/{objectID}`."""
import pytest
from pydantic import ValidationError

from models import ArtworkObject
from utils.logger import get_logger

logger = get_logger("met_api.tests.object")
pytestmark = pytest.mark.usefixtures("log_test_name")

class TestGetObjectById:
    """Получение карточки произведения по ID."""

    @pytest.mark.smoke
    def test_returns_200_for_valid_id(self, api_client, known_object_ids):
        object_id = known_object_ids["van_gogh_wheat_field"]
        response = api_client.get_object(object_id)
        assert response.status_code == 200, (
            f"Ожидался 200, получен {response.status_code}: {response.text[:200]}"
        )

    @pytest.mark.smoke
    def test_response_matches_pydantic_model(self, api_client, known_object_ids):
        object_id = known_object_ids["van_gogh_wheat_field"]
        response = api_client.get_object(object_id)
        assert response.status_code == 200

        try:
            artwork = ArtworkObject.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError для objectID=%s\nОтвет API (полный):\n%s",
                object_id,
                response.text,
            )
            pytest.fail(f"Ответ не соответствует модели ArtworkObject:\n{exc}")

        assert artwork.objectID == object_id
        assert artwork.title, "Поле title не должно быть пустым"
        logger.info(
            "Объект %s валидирован: %r — %s",
            artwork.objectID,
            artwork.title,
            artwork.artistDisplayName,
        )

    def test_data_consistency_dates(self, api_client, known_object_ids):
        """Если обе даты заданы, начальная не должна быть позже конечной."""
        object_id = known_object_ids["vermeer_young_woman"]
        response = api_client.get_object(object_id)
        assert response.status_code == 200
        try:
            artwork = ArtworkObject.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError для objectID=%s\nОтвет API (полный):\n%s",
                object_id,
                response.text,
            )
            pytest.fail(f"Ответ не соответствует модели ArtworkObject:\n{exc}")
        if artwork.objectBeginDate is not None and artwork.objectEndDate is not None:
            assert artwork.objectBeginDate <= artwork.objectEndDate, (
                f"objectBeginDate ({artwork.objectBeginDate}) > "
                f"objectEndDate ({artwork.objectEndDate})"
            )

    def test_image_consistency(self, api_client, known_object_ids):
        """Если есть основное изображение — должно быть и его маленькое превью."""
        object_id = known_object_ids["monet_water_lilies"]
        response = api_client.get_object(object_id)
        assert response.status_code == 200
        try:
            artwork = ArtworkObject.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError для objectID=%s\nОтвет API (полный):\n%s",
                object_id,
                response.text,
            )
            pytest.fail(f"Ответ не соответствует модели ArtworkObject:\n{exc}")
        if artwork.primaryImage:
            assert artwork.primaryImageSmall, (
                "При наличии primaryImage должен быть и primaryImageSmall"
            )
            assert artwork.primaryImage.startswith("https://"), (
                "URL изображения должен использовать HTTPS"
            )

    @pytest.mark.parametrized
    @pytest.mark.parametrize(
        "alias",
        [
            "van_gogh_wheat_field",
            "vermeer_young_woman",
            "monet_water_lilies",
            "renoir_madame",
            "japanese_quail",
        ],
    )
    def test_known_objects_smoke(self, api_client, known_object_ids, alias):
        """Smoke-параметризация: все эталонные объекты доступны и валидны."""
        object_id = known_object_ids[alias]
        response = api_client.get_object(object_id)
        assert response.status_code == 200
        try:
            artwork = ArtworkObject.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError для alias=%s objectID=%s\nОтвет API (полный):\n%s",
                alias,
                object_id,
                response.text,
            )
            pytest.fail(f"Ответ не соответствует модели ArtworkObject:\n{exc}")
        assert artwork.objectID == object_id

class TestGetObjectByIdNegative:
    """Негативные сценарии."""

    @pytest.mark.negative
    def test_nonexistent_id_returns_404(self, api_client):
        response = api_client.get_object(999_999_999)
        assert response.status_code == 404, (
            f"Ожидался 404 для несуществующего ID, получен {response.status_code}"
        )

    @pytest.mark.negative
    def test_zero_id(self, api_client):
        """Нулевой ID должен вернуть ошибку."""
        response = api_client.get_object(0)
        assert response.status_code in (400, 404), (
            f"Ожидалась клиентская ошибка для ID=0, получен {response.status_code}"
        )

    @pytest.mark.negative
    @pytest.mark.parametrize("invalid_id", ["abc", "-1", "1.5", "%20"])
    def test_invalid_id_format(self, api_client, invalid_id):
        """Некорректные форматы ID — 4xx-ошибка, не 5xx и не 200."""
        response = api_client.get_object(invalid_id)
        assert 400 <= response.status_code < 500, (
            f"Ожидался клиентский статус, получен {response.status_code} "
            f"для ID={invalid_id!r}"
        )

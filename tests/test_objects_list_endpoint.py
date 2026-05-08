"""Тесты эндпоинта `GET /objects` (список всех ID)."""
import pytest
from pydantic import ValidationError

from models import ArtworkObject, ObjectsListResponse
from utils.logger import get_logger

logger = get_logger("met_api.tests.objects")
pytestmark = pytest.mark.usefixtures("log_test_name")

class TestObjectsList:

    @pytest.mark.smoke
    def test_returns_200_and_valid_schema(self, api_client):
        response = api_client.get_objects()
        assert response.status_code == 200
        try:
            data = ObjectsListResponse.model_validate(response.json())
        except ValidationError as exc:
            pytest.fail(f"Не соответствует ObjectsListResponse:\n{exc}")
        assert data.total > 0
        assert data.objectIDs is not None and len(data.objectIDs) > 0

    @pytest.mark.slow
    def test_total_matches_list_length(self, api_client):
        """Для общего списка total = len(objectIDs)."""
        response = api_client.get_objects()
        assert response.status_code == 200
        data = ObjectsListResponse.model_validate(response.json())
        assert data.total == len(data.objectIDs), (
            f"total={data.total}, фактическая длина={len(data.objectIDs)}"
        )

    def test_filter_by_department(self, api_client):
        """departmentIds=11 (European Paintings) → объекты из этого департамента."""
        response = api_client.get_objects(department_ids="11")
        assert response.status_code == 200
        data = ObjectsListResponse.model_validate(response.json())
        assert data.total > 0 and data.objectIDs

        # Проверяем первый объект — он действительно из European Paintings
        first = api_client.get_object(data.objectIDs[0])
        assert first.status_code == 200
        artwork = ArtworkObject.model_validate(first.json())
        assert artwork.department == "European Paintings"

    def test_filter_by_multiple_departments(self, api_client):
        """departmentIds=11|9 → объекты из двух департаментов."""
        response = api_client.get_objects(department_ids="11|9")
        assert response.status_code == 200
        data = ObjectsListResponse.model_validate(response.json())
        assert data.total > 0

    def test_filter_by_metadata_date(self, api_client):
        """Фильтр metadataDate возвращает 200 даже для далёкой даты."""
        response = api_client.get_objects(metadata_date="2018-01-01")
        assert response.status_code == 200
        ObjectsListResponse.model_validate(response.json())
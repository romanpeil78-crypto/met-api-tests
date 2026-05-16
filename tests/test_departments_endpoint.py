"""Тесты эндпоинта `GET /departments`."""
import pytest
from pydantic import ValidationError

from models import DepartmentsResponse
from utils.logger import get_logger

logger = get_logger("met_api.tests.departments")
pytestmark = pytest.mark.usefixtures("log_test_name")


def _validate_departments(response) -> DepartmentsResponse:
    try:
        return DepartmentsResponse.model_validate(response.json())
    except ValidationError as exc:
        logger.error(
            "ValidationError DepartmentsResponse\nОтвет API (полный):\n%s",
            response.text,
        )
        raise


class TestDepartments:

    @pytest.mark.smoke
    def test_returns_200_and_valid_schema(self, api_client):
        response = api_client.get_departments()
        assert response.status_code == 200
        try:
            data = DepartmentsResponse.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError DepartmentsResponse\nОтвет API (полный):\n%s",
                response.text,
            )
            pytest.fail(f"Не соответствует DepartmentsResponse:\n{exc}")
        assert len(data.departments) > 0

    def test_unique_department_ids(self, api_client):
        response = api_client.get_departments()
        data = _validate_departments(response)
        ids = [d.departmentId for d in data.departments]
        assert len(ids) == len(set(ids)), "ID департаментов должны быть уникальны"

    def test_non_empty_display_names(self, api_client):
        response = api_client.get_departments()
        data = _validate_departments(response)
        for dept in data.departments:
            assert dept.displayName.strip(), (
                f"Пустой displayName у департамента {dept.departmentId}"
            )

    def test_known_department_present(self, api_client):
        """Asian Art (id=6) — стабильный департамент, должен быть всегда."""
        response = api_client.get_departments()
        data = _validate_departments(response)
        names = {d.displayName for d in data.departments}
        assert "Asian Art" in names, (
            f"'Asian Art' не найден среди {names}"
        )

    def test_response_time_reasonable(self, api_client):
        """Эндпоинт лёгкий — должен отвечать быстро."""
        response = api_client.get_departments()
        assert response.status_code == 200
        elapsed = response.elapsed.total_seconds()
        assert elapsed < 10, f"Слишком медленный ответ: {elapsed:.2f}s"

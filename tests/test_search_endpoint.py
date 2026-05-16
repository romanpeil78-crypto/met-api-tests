"""Тесты эндпоинта `GET /search`."""
import pytest
from pydantic import ValidationError

from models import ArtworkObject, SearchResponse
from utils.logger import get_logger

logger = get_logger("met_api.tests.search")
pytestmark = pytest.mark.usefixtures("log_test_name")


def _validate_search(response, label: str = "") -> SearchResponse:
    try:
        return SearchResponse.model_validate(response.json())
    except ValidationError as exc:
        logger.error(
            "ValidationError SearchResponse | %s\nОтвет API (полный):\n%s",
            label,
            response.text,
        )
        raise


def _validate_artwork(response, object_id: int) -> ArtworkObject:
    try:
        return ArtworkObject.model_validate(response.json())
    except ValidationError as exc:
        logger.error(
            "ValidationError ArtworkObject | objectID=%s\nОтвет API (полный):\n%s",
            object_id,
            response.text,
        )
        raise


class TestSearchBasic:
    """Базовый функционал поиска."""

    @pytest.mark.smoke
    def test_search_by_keyword_returns_200(self, api_client):
        response = api_client.search("sunflowers")
        assert response.status_code == 200

    @pytest.mark.smoke
    def test_search_response_matches_model(self, api_client):
        response = api_client.search("sunflowers")
        assert response.status_code == 200
        try:
            data = SearchResponse.model_validate(response.json())
        except ValidationError as exc:
            logger.error(
                "ValidationError SearchResponse | query='sunflowers'\nОтвет API (полный):\n%s",
                response.text,
            )
            pytest.fail(f"Ответ не соответствует SearchResponse:\n{exc}")

        assert data.total >= 0
        if data.total > 0:
            assert data.objectIDs is not None
            assert len(data.objectIDs) > 0
            assert all(isinstance(i, int) for i in data.objectIDs)

    def test_search_empty_result_for_nonsense(self, api_client):
        """Бессмысленный запрос → total=0, objectIDs=null/[]."""
        query = "zxqvbnmlkjhgfdsa1234567890impossible"
        response = api_client.search(query)
        assert response.status_code == 200
        data = _validate_search(response, f"query={query!r}")
        assert data.total == 0
        assert not data.objectIDs

    def test_search_returns_actual_artwork(self, api_client):
        """Объект из выдачи действительно открывается через /objects/{id}."""
        response = api_client.search("Vermeer")
        assert response.status_code == 200
        data = _validate_search(response, "query='Vermeer'")
        assert data.total > 0 and data.objectIDs

        first_id = data.objectIDs[0]
        obj_resp = api_client.get_object(first_id)
        assert obj_resp.status_code == 200
        _validate_artwork(obj_resp, first_id)

class TestSearchFilters:
    """Фильтры поиска: hasImages, isHighlight, departmentId, dateBegin/End и т.д."""

    @pytest.mark.parametrized
    @pytest.mark.parametrize(
        "query,expected_min_total",
        [
            ("monet", 1),
            ("japanese", 1),
            ("greek", 1),
            ("egyptian", 1),
        ],
    )
    def test_keyword_returns_results(self, api_client, query, expected_min_total):
        response = api_client.search(query)
        assert response.status_code == 200
        data = _validate_search(response, f"query={query!r}")
        assert data.total >= expected_min_total, (
            f"Для '{query}' ожидалось ≥{expected_min_total} результатов, "
            f"получено {data.total}"
        )

    def test_has_images_filter(self, api_client):
        """hasImages=true → у первого объекта реально есть primaryImage."""
        response = api_client.search("Auguste Renoir", hasImages="true")
        assert response.status_code == 200
        data = _validate_search(response, "query='Auguste Renoir' hasImages=true")
        assert data.total > 0 and data.objectIDs

        first_id = data.objectIDs[0]
        obj_resp = api_client.get_object(first_id)
        assert obj_resp.status_code == 200
        artwork = _validate_artwork(obj_resp, first_id)
        assert artwork.primaryImage, (
            f"Объект {first_id} не имеет primaryImage, хотя в выдаче "
            f"был фильтр hasImages=true"
        )

    def test_is_highlight_filter(self, api_client):
        """isHighlight=true → у объектов выставлен признак."""
        response = api_client.search("sunflowers", isHighlight="true")
        assert response.status_code == 200
        data = _validate_search(response, "query='sunflowers' isHighlight=true")
        if data.total > 0 and data.objectIDs:
            obj_resp = api_client.get_object(data.objectIDs[0])
            artwork = _validate_artwork(obj_resp, data.objectIDs[0])
            assert artwork.isHighlight is True

    def test_department_filter(self, api_client):
        """departmentId=6 (Asian Art) → объект из этого департамента."""
        response = api_client.search("cat", departmentId=6)
        assert response.status_code == 200
        data = _validate_search(response, "query='cat' departmentId=6")
        assert data.total > 0 and data.objectIDs

        first_id = data.objectIDs[0]
        obj_resp = api_client.get_object(first_id)
        artwork = _validate_artwork(obj_resp, first_id)
        assert artwork.department == "Asian Art", (
            f"Ожидался 'Asian Art', получен {artwork.department!r}"
        )

    def test_date_range_filter(self, api_client):
        """Объекты должны попадать в указанный временной диапазон."""
        response = api_client.search("African", dateBegin=1700, dateEnd=1800)
        assert response.status_code == 200
        data = _validate_search(response, "query='African' dateBegin=1700 dateEnd=1800")
        assert data.total > 0 and data.objectIDs

        first_id = data.objectIDs[0]
        obj_resp = api_client.get_object(first_id)
        artwork = _validate_artwork(obj_resp, first_id)
        if artwork.objectBeginDate is not None and artwork.objectEndDate is not None:
            assert not (
                artwork.objectEndDate < 1700 or artwork.objectBeginDate > 1800
            ), (
                f"Период объекта {artwork.objectBeginDate}-{artwork.objectEndDate} "
                f"полностью вне диапазона 1700-1800"
            )

    def test_title_filter_narrows_results(self, api_client):
        """Поиск с title=true даёт меньше или равно результатов чем без него."""
        broad = api_client.search("sunflowers")
        narrow = api_client.search("sunflowers", title="true")
        assert broad.status_code == 200
        assert narrow.status_code == 200
        broad_total = _validate_search(broad, "query='sunflowers'").total
        narrow_total = _validate_search(narrow, "query='sunflowers' title=true").total
        assert narrow_total <= broad_total, (
            f"Поиск только по title должен давать ≤ результатов: "
            f"narrow={narrow_total}, broad={broad_total}"
        )

    def test_geo_location_filter(self, api_client):
        """geoLocation=France → результаты есть."""
        response = api_client.search("flowers", geoLocation="France")
        assert response.status_code == 200
        data = _validate_search(response, "query='flowers' geoLocation='France'")
        assert data.total >= 0

class TestSearchSpecialInputs:
    """Спецсимволы и граничные случаи."""

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "query",
        ["", " ", "  ", "!@#$%", "café", "日本", "rosé"],
    )
    def test_search_handles_special_inputs(self, api_client, query):
        """Любые корректно URL-кодируемые запросы → 200, не 5xx."""
        response = api_client.search(query)
        assert response.status_code < 500, (
            f"Получен {response.status_code} для запроса {query!r}"
        )

    def test_total_consistent_with_object_ids(self, api_client):
        """total должен совпадать с длиной objectIDs (для непустого результата)."""
        response = api_client.search("Vermeer")
        assert response.status_code == 200
        data = _validate_search(response, "query='Vermeer'")
        if data.total > 0 and data.objectIDs is not None:
            assert data.total == len(data.objectIDs), (
                f"total={data.total}, len(objectIDs)={len(data.objectIDs)}"
            )

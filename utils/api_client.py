"""HTTP client for Met Museum API with retry, timeouts and logging."""
import time
from typing import Any, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from utils.logger import get_logger

logger = get_logger("met_api.client")

BASE_URL = "https://collectionapi.metmuseum.org/public/collection/v1"
DEFAULT_TIMEOUT = 15

class MetApiClient:
    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = self._build_session()

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=(500, 502, 503, 504),
            allowed_methods=("GET",),
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        session.headers.update({"Accept": "application/json"})
        return session

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict] = None,
    ) -> requests.Response:
        url = f"{self.base_url}{path}"
        logger.info("REQ %s %s params=%s", method, url, params or {})
        start = time.perf_counter()
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            logger.error("ERR %s %s: %s", method, url, exc)
            raise
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "RES %s %s %d (%.0f ms, %d B)",
            method,
            url,
            response.status_code,
            elapsed_ms,
            len(response.content),
        )
        if response.status_code >= 400:
            logger.warning(
                "Bad response %d, body: %s",
                response.status_code,
                response.text[:300],
            )
        return response

    def get_object(self, object_id):
        return self._request("GET", f"/objects/{object_id}")

    def get_objects(
        self,
        department_ids: Optional[str] = None,
        metadata_date: Optional[str] = None,
    ) -> requests.Response:
        params: dict = {}
        if department_ids is not None:
            params["departmentIds"] = department_ids
        if metadata_date is not None:
            params["metadataDate"] = metadata_date
        return self._request("GET", "/objects", params=params or None)

    def get_departments(self) -> requests.Response:
        return self._request("GET", "/departments")

    def search(self, query: str, **filters) -> requests.Response:
        params: dict = {"q": query, **filters}
        return self._request("GET", "/search", params=params)

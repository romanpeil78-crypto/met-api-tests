# Met Museum API — Автотесты

Набор автоматизированных тестов для публичного API
[Метрополитен-музея](https://metmuseum.github.io) на стеке **Python + Pytest + Pydantic**.

## Покрытые эндпоинты

- `GET /objects` — список ID объектов (с фильтрами `departmentIds`, `metadataDate`)
- `GET /objects/{id}` — карточка произведения
- `GET /departments` — список департаментов
- `GET /search` — поиск с фильтрами `q`, `title`, `tags`, `hasImages`,
  `isHighlight`, `isOnView`, `departmentId`, `medium`, `geoLocation`,
  `dateBegin/dateEnd`, `artistOrCulture`

## Структура проекта

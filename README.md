# Horse Tours API (Django + DRF)

Тема: конные туры. Сущности: Category (конный/пеший/мото), Tour, Booking.

## Запуск
```
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
- Swagger (документация API): http://127.0.0.1:8000/api/docs/
- LIST:   GET /api/tours/ · /api/categories/ · /api/bookings/
- DETAIL: GET /api/tours/<id>/ · /api/categories/<id>/ · /api/bookings/<id>/
- POST /api/bookings/ — бронирование; GET /api/tours/<id>/weather/ — внешний сервис (502 при сбое)

## Тесты (20 шт.: позитивные + негативные)
```
pytest
```
Отчёт сохраняется библиотекой **pytest-html** в `docs/test_report.html` — прикладывайте его (и скрины) в документацию.

## Обработка ошибок (tours/errors.py)
Единый JSON-формат `{"error": "...", "detail": ...}`: 400, 404, 405, 502 (BadGateway), 500 (любое необработанное исключение).

## Скриншоты для документации
Сделайте в Swagger (/api/docs/): GET /api/tours/ (LIST), GET /api/tours/{id}/ (DETAIL), ответ 404, 400 при POST /api/bookings/, 502 на /weather/.

# GuideMatch (Django)

Платформа поиска местных гидов и туров по Казахстану, перенесённая на Django.

## Возможности
- Каталог из 12 туров по 6 регионам Казахстана и 8 проверенных гидов (SQLite / Django ORM + Django Admin).
- Мультиязычность (`kk` / `ru` / `en`) с переключением в шапке и сохранением выбора в сессии.
- Фильтрация по городу отправления (`from`), поисковому запросу (`q`), региону, транспорту и сложности.
- Интерактивная карта Казахстана на Leaflet с маршрутами, остановками (включая ночёвки и фото) и API трассировки (`/api/trace-route/`) через OSRM / Valhalla с fallback на схему.
- Калькулятор комиссии 12% на главной странице и бронирование дат выезда (следующие 6 суббот) с проверкой оставшихся мест и эскроу-разбивкой в `/bookings/`.

## Запуск

```powershell
cd C:\Users\user\.gemini\antigravity\scratch\pypro-django
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_catalog
.\.venv\Scripts\python.exe manage.py runserver 8000
```

После запуска откройте `http://127.0.0.1:8000/`.
Админ-панель доступна на `/admin/` (при необходимости создайте суперпользователя командой `manage.py createsuperuser`).

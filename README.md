# Mood-Reader
Книжный Терапевт
Веб-сервис рекомендаций книг на основе анализа настроения пользователей с использованием методов обработки естественного языка.
## Запуск приложения для разработки
- `python -m venv venv` - создание виртуального окружения
- `venv\Scripts\activate` - войти в виртуальное окружение
- `source venv/Scripts/activate` - или войти в виртуальное окружение
- `pip install -r requirements` - установка зависимостей
- `python manage.py runserver` или `Ctrl+F5` - запустить сервер для разработки на http://127.0.0.1:8000
- `pip install -r requirements.txt` - установка зависимостей

- `python manage.py makemigrations` - загрузка моделей
- `python manage.py migrate` - применение миграций(создание бд)

- `python manage.py createsuperuser` - создание суперпользователя для джанго

загрузка фикстур книг:
- `python manage.py loaddata authors.json`
- `python manage.py loaddata genres.json`
- `python manage.py loaddata books.json`


`python manage.py compute_embeddings` - вычисление эмбеддингов
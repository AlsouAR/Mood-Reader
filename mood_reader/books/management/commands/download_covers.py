import os
import requests
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from books.models import Book
from django.conf import settings

class Command(BaseCommand):
    help = 'Скачивает обложки для книг по URL из поля image_url'

    def handle(self, *args, **options):
        for book in Book.objects.filter(image='', image_url__isnull=False): # Ищем книги с URL, но без файла
            if not book.image_url:
                continue

            try:
                # Получаем имя файла из URL (последняя часть ссылки)
                image_filename = book.image_url.split('/')[-1]
                # Формируем путь, куда сохраним файл
                save_path = os.path.join(settings.MEDIA_ROOT, 'books_covers', image_filename)

                # Скачиваем изображение
                response = requests.get(book.image_url, stream=True)
                if response.status_code == 200:
                    # Сохраняем файл в поле image модели
                    book.image.save(image_filename, ContentFile(response.content), save=False)
                    book.save()
                    self.stdout.write(self.style.SUCCESS(f'Успешно: {book.title}'))
                else:
                    self.stdout.write(self.style.ERROR(f'Ошибка загрузки: {book.title}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Ошибка для {book.title}: {e}'))
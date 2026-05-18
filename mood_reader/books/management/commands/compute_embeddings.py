from django.core.management.base import BaseCommand
from books.models import Book
from books.nlp_utils import get_embedding

class Command(BaseCommand):
    help = 'Вычисляет эмбеддинги для книг, у которых они отсутствуют'

    def handle(self, *args, **options):
        books = Book.objects.filter(embedding__isnull=True)
        count = books.count()
        if count == 0:
            self.stdout.write(self.style.SUCCESS('Все книги уже имеют эмбеддинги.'))
            return
        
        self.stdout.write(f'Найдено {count} книг без эмбеддингов. Начинаем обработку...')
        for book in books:
            self.stdout.write(f'  Обработка: {book.title}')
            emb = get_embedding(book.annotation)
            book.embedding = emb.tolist()
            book.save()
        self.stdout.write(self.style.SUCCESS('Готово!'))
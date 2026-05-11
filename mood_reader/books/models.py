from django.db import models
from django.utils.text import slugify

class Author(models.Model):
    name = models.CharField(max_length=200, unique=False, verbose_name="Имя автора")
    slug = models.SlugField(max_length=200, unique=True, blank=True, verbose_name="URL")

    # для встретившихся одинаковых авторов 
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug_candidate = base_slug
            counter = 1
            while Author.objects.filter(slug=slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'authors'
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название жанра")
    slug = models.SlugField(max_length=100, unique=True, blank=True, verbose_name="URL")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'genres'
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"


class Book(models.Model):
    title = models.CharField(max_length=300, verbose_name="Название книги")
    slug = models.SlugField(max_length=300, unique=True, blank=True, verbose_name="URL")
    authors = models.ManyToManyField(Author, related_name="books", verbose_name="Авторы")
    genres = models.ManyToManyField(Genre, related_name="books", verbose_name="Жанры")
    annotation = models.TextField(verbose_name="Аннотация")
    image = models.ImageField(
        upload_to="books_covers/",
        blank=True,
        null=True,
        verbose_name="Обложка (файл)"
    )
    image_url = models.URLField(blank=True, null=True, verbose_name="URL обложки")
    
    # Необязательные поля 
    rating = models.FloatField(null=True, blank=True, verbose_name="Рейтинг")
    reviews_count = models.IntegerField(null=True, blank=True, verbose_name="Количество отзывов")
    
    pages = models.IntegerField(null=True, blank=True, verbose_name="Страниц")
    publication_year = models.IntegerField(null=True, blank=True, verbose_name="Год издания")
    
    # Эмбеддинг аннотации (будет заполнен позже, после обработки NLP)
    embedding = models.JSONField(null=True, blank=True, verbose_name="Эмбеддинг аннотации")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    # для встретившихся одинаковых названий книг 
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug_candidate = base_slug
            counter = 1
            while Book.objects.filter(slug=slug_candidate).exists():
                slug_candidate = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug_candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'books'
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
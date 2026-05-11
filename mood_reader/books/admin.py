from django.contrib import admin
from .models import Author, Genre, Book

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'display_authors', 'publication_year', 'rating')
    search_fields = ('title', 'authors__name')
    list_filter = ('genres', 'publication_year')
    filter_horizontal = ('authors', 'genres')
    
    def display_authors(self, obj):
        return ", ".join([a.name for a in obj.authors.all()])
    display_authors.short_description = 'Авторы'
# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from books.models import Book

class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/',blank=True,null=True,verbose_name="Аватар")
    bio = models.TextField(max_length=500,blank=True,default='',verbose_name="О себе")
    # Настройки уведомлений
    push_notifications = models.BooleanField(default=True,verbose_name="Push-уведомления")
    email_newsletter = models.BooleanField(default=False,verbose_name="Email-рассылка")
    # Избранные книги
    favorites = models.ManyToManyField(Book,related_name='favorited_by',blank=True,verbose_name="Избранные книги")

    def __str__(self):
        return self.username

    class Meta:
        db_table = 'users'  
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

        
class SearchHistory(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='search_history',verbose_name="Пользователь")
    mood = models.CharField(max_length=100,verbose_name="Настроение")
    created_at = models.DateTimeField(auto_now_add=True,verbose_name="Дата поиска")
    # Необязательно: можно хранить список рекомендованных книг (ManyToMany)
    recommended_books = models.ManyToManyField(Book, blank=True, related_name='recommended_in_searches', verbose_name="Рекомендованные книги")

    def __str__(self):
        return f"{self.user.username} - {self.mood} ({self.created_at.date()})"

    class Meta:
        db_table = 'search_history'
        verbose_name = "Запрос поиска"
        verbose_name_plural = "История поиска"
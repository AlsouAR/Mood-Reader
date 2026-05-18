from django.urls import path
from books import views

app_name = 'books'

urlpatterns = [
    path('results/', views.results, name='results'),
    path('api/book/<int:book_id>/', views.book_detail_json, name='book_detail_json'),
    path('toggle-favorite/<int:book_id>/', views.toggle_favorite, name='toggle_favorite'),
]
from django.shortcuts import render

from books.models import Book
from books.nlp_utils import get_embedding, compute_cosine_similarities
import numpy as np

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

def results(request):
    mood = request.GET.get('mood', '')
    custom_mood = request.GET.get('custom_mood', '')
    query_text = custom_mood if custom_mood else mood 
    if not query_text:
        return render(request, 'books/results.html', {'books': [], 'mood_display': ''})
    
    # Эмбеддинг запроса
    query_emb = get_embedding(query_text)
    
    # Берём книги, у которых есть эмбеддинги
    books = list(Book.objects.filter(embedding__isnull=False)
             .prefetch_related('authors', 'genres'))
    if not books:
        return render(request, 'books/results.html', {'books': [], 'mood': query_text, 'error': 'Нет книг с эмбеддингами'})
    
    # Готовим матрицу эмбеддингов
    book_embeddings = [np.array(book.embedding) for book in books]
    
    # Считаем близость
    similarities = compute_cosine_similarities(query_emb, book_embeddings)
    
    # Сортируем книги по убыванию близости
    paired = sorted(zip(books, similarities), key=lambda x: x[1], reverse=True)
    top_books = [p[0] for p in paired[:12]]
    
    # Сохраняем историю поиска (если пользователь авторизован)
    if request.user.is_authenticated:
        from users.models import SearchHistory
        history = SearchHistory.objects.create(user=request.user, mood=query_text)
        history.recommended_books.add(*top_books)
    
    context = {
        'title': 'Books',
        'content': 'Результаты поиска',
        'books': top_books,
        'mood_display': query_text,
        'books_count': len(top_books)
    }
    return render(request, 'books/results.html', context)


def book_detail_json(request, book_id):
    book = get_object_or_404(Book.objects.prefetch_related('authors', 'genres'), id=book_id)
    first_genre = book.genres.first()
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = request.user.favorites.filter(id=book_id).exists()
    data = {
        'title': book.title,
        'author': ', '.join(book.authors.values_list('name', flat=True)),
        'genre': first_genre.name if first_genre else '',
        'annotation': book.annotation,
        'rating': float(book.rating) if book.rating else 0,
        'reviews_count': book.reviews_count,
        'pages': book.pages,
        'year': book.publication_year,
        'cover_url': book.image.url if book.image else (book.image_url if book.image_url else ''),
        'is_favorite': is_favorite,
    }
    return JsonResponse(data)


@require_POST
def toggle_favorite(request, book_id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    book = get_object_or_404(Book, id=book_id)
    if request.user.favorites.filter(id=book_id).exists():
        request.user.favorites.remove(book)
        is_favorite = False
    else:
        request.user.favorites.add(book)
        is_favorite = True
    
    return JsonResponse({
        'is_favorite': is_favorite,
        'favorites_count': request.user.favorites.count()
    })
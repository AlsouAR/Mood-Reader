from django.shortcuts import render
from books.models import Book, Genre
from books.nlp_utils import get_embedding, compute_cosine_similarities
import numpy as np
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import timedelta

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
        return render(request, 'books/results.html', {'books': [], 'mood_display': query_text})
    
    # Готовим матрицу эмбеддингов
    book_embeddings = [np.array(book.embedding) for book in books]
    
    # Считаем близость
    similarities = compute_cosine_similarities(query_emb, book_embeddings)
    
    # Сортируем книги по убыванию близости
    paired = sorted(zip(books, similarities), key=lambda x: x[1], reverse=True)
    top_books = [p[0] for p in paired[:30]]
    
    # Сохраняем историю поиска (если пользователь авторизован)
    if request.user.is_authenticated:
        from users.models import SearchHistory
        
        # Проверяем, не было ли недавнего (менее 2 секунд назад) такого же запроса
        last_search = SearchHistory.objects.filter(
            user=request.user,
            mood=query_text
        ).order_by('-created_at').first()
        
        if not last_search or (timezone.now() - last_search.created_at) > timedelta(seconds=2):
            history = SearchHistory.objects.create(user=request.user, mood=query_text)
            history.recommended_books.add(*top_books)
    
    genres = Genre.objects.all()
    
    # --- Фильтрация по параметрам ---
    genre_slug = request.GET.get('genre', '')
    author_query = request.GET.get('author', '').strip()
    rating_min = request.GET.get('rating', '')
    if rating_min:
        try:
            rating_min = float(rating_min)
        except ValueError:
            rating_min = None
    
    filtered_books = top_books
    if genre_slug:
        filtered_books = [b for b in filtered_books if b.genres.filter(slug=genre_slug).exists()]
    if author_query:
        filtered_books = [b for b in filtered_books if any(author_query.lower() in a.name.lower() for a in b.authors.all())]
    if rating_min:
        filtered_books = [b for b in filtered_books if b.rating and b.rating >= rating_min]
    
    context = {
        'title': 'Books',
        'content': 'Результаты поиска',
        'books': filtered_books[:12], 
        'mood_display': query_text,
        'books_count': len(filtered_books),
        'genres': genres,
        'current_genre': genre_slug,
        'current_rating': rating_min,
        'current_author': author_query,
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
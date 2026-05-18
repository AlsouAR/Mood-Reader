// Получение CSRF токена из cookie
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Переключение избранного (вызывается при клике на сердечко или кнопку в модалке)
function toggleFavorite(bookId, buttonElement) {
    const csrftoken = getCookie('csrftoken');
    if (!csrftoken) {
        alert('Пожалуйста, войдите в аккаунт, чтобы добавлять книги в избранное');
        return;
    }

    fetch(`/books/toggle-favorite/${bookId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrftoken,
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({})
    })
    .then(response => response.json())
    .then(data => {
        if (data.is_favorite) {
            buttonElement.classList.add('active');
            // Обновляем текст кнопки в модалке, если она открыта
            const modalBtn = document.getElementById('modalFavoriteBtn');
            if (modalBtn) modalBtn.textContent = 'В избранном';
        } else {
            buttonElement.classList.remove('active');
            const modalBtn = document.getElementById('modalFavoriteBtn');
            if (modalBtn) modalBtn.textContent = 'Добавить в избранное';
        }
    })
    .catch(error => console.error('Ошибка при переключении избранного:', error));
}

// Открытие модального окна с деталями книги
function openBookModal(bookId) {
    fetch(`/books/api/book/${bookId}/`)
        .then(response => response.json())
        .then(book => {
            // Заполнение данных
            document.getElementById('modalBookCover').src = book.cover_url || '/static/images/default-cover.jpg';
            document.getElementById('modalBookGenre').textContent = book.genre;
            document.getElementById('modalBookTitle').textContent = book.title;
            document.getElementById('modalBookAuthor').textContent = book.author;
            document.getElementById('modalBookPages').textContent = book.pages ? book.pages + ' стр.' : '';
            document.getElementById('modalBookYear').textContent = book.year;
            document.getElementById('modalBookAnnotation').textContent = book.annotation;
            const starsHtml = generateStars(book.rating);
            document.getElementById('modalBookRating').innerHTML = starsHtml + `<span class="rating-value">${book.rating}</span><span class="rating-count">(${book.reviews_count})</span>`;
            
            // Настройка кнопки избранного в модалке
            const modalBtn = document.getElementById('modalFavoriteBtn');
            if (book.is_favorite) {
                modalBtn.textContent = 'В избранном';
            } else {
                modalBtn.textContent = 'Добавить в избранное';
            }
            // Обработчик клика по кнопке в модалке
            modalBtn.onclick = function() {
                const heartBtn = document.querySelector(`.btn-favorite[data-book-id="${bookId}"]`);
                if (heartBtn) {
                    toggleFavorite(bookId, heartBtn);
                } else {
                    // Если по какой-то причине сердечка нет (например, модалка вызвана не из карточки)
                    const tempBtn = document.createElement('div');
                    toggleFavorite(bookId, tempBtn);
                }
            };
            
            document.getElementById('bookModal').classList.add('active');
            document.body.style.overflow = 'hidden';
        })
        .catch(error => console.error('Ошибка загрузки книги:', error));
}

// Закрытие модального окна
function closeBookModal() {
    document.getElementById('bookModal').classList.remove('active');
    document.body.style.overflow = '';
}

// Генерация звёзд рейтинга
function generateStars(rating) {
    const fullStars = Math.floor(rating);
    const hasHalf = rating % 1 >= 0.5;
    let html = '<div class="stars">';
    for (let i = 0; i < fullStars; i++) {
        html += '<svg class="star filled" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>';
    }
    if (hasHalf) {
        html += '<svg class="star half" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>';
    }
    html += '</div>';
    return html;
}

// Закрытие модалки по клавише Escape
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeBookModal();
    }
});
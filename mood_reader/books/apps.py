from django.apps import AppConfig

import threading

class BooksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'books'

    def ready(self):
        # Фоновая загрузка модели
        def load():
            from books.nlp_utils import load_model
            load_model()
        thread = threading.Thread(target=load)
        thread.daemon = True
        thread.start()
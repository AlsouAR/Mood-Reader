import numpy as np
from transformers import AutoTokenizer, AutoModel
import torch
import logging

logger = logging.getLogger(__name__)

_tokenizer = None
_model = None

def load_model():
    global _tokenizer, _model
    # Если модель уже загружена (и токенизатор тоже), просто возвращаем
    if _model is not None and _tokenizer is not None:
        return _tokenizer, _model
    
    # Если загружен только токенизатор, но модель нет – сбрасываем и загружаем заново
    logger.info("Загрузка лёгкой модели rubert-tiny2 (размерность 312)...")
    _tokenizer = AutoTokenizer.from_pretrained("cointegrated/rubert-tiny2")
    _model = AutoModel.from_pretrained("cointegrated/rubert-tiny2")
    _model.eval()
    logger.info("Модель успешно загружена")
    return _tokenizer, _model

def get_embedding(text: str) -> np.ndarray:
    """Возвращает эмбеддинг текста размерностью 312"""
    if not text or not text.strip():
        return np.zeros(312)
    
    tokenizer, model = load_model()
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
    
    # Усреднение токенов с учётом маски (игнорируем паддинги)
    attention_mask = inputs['attention_mask']
    token_embeddings = outputs.last_hidden_state
    masked = token_embeddings * attention_mask.unsqueeze(-1)
    summed = torch.sum(masked, dim=1)
    counts = torch.clamp(attention_mask.sum(dim=1, keepdim=True), min=1e-9)
    mean_embedding = summed / counts
    return mean_embedding.squeeze().numpy()

def compute_cosine_similarities(query_emb: np.ndarray, book_embeddings: list) -> np.ndarray:
    """
    Принимает вектор запроса и список векторов книг.
    Возвращает массив косинусной близости (от 0 до 1) для каждой книги.
    """
    if not book_embeddings:
        return np.array([])
    from sklearn.metrics.pairwise import cosine_similarity
    # Преобразуем в numpy-матрицу
    emb_matrix = np.array([emb if isinstance(emb, np.ndarray) else np.array(emb) for emb in book_embeddings])
    query_emb = query_emb.reshape(1, -1)
    return cosine_similarity(query_emb, emb_matrix)[0]



# from transformers import AutoTokenizer, AutoModel
# import torch
# import numpy as np
# from sklearn.metrics.pairwise import cosine_similarity
# import logging

# logger = logging.getLogger(__name__)

# # Глобальные переменные для модели (загружаются один раз при первом вызове)
# _tokenizer = None
# _model = None

# def load_model():
#     """Загружает модель RuBERT и токенизатор (ленивая загрузка)"""
#     global _tokenizer, _model
#     if _tokenizer is None:
#         logger.info("Загрузка модели RuBERT...")
#         _tokenizer = AutoTokenizer.from_pretrained("DeepPavlov/rubert-base-cased")
#         _model = AutoModel.from_pretrained("DeepPavlov/rubert-base-cased")
#         _model.eval()
#         logger.info("Модель загружена")
#     return _tokenizer, _model

# def get_embedding(text: str) -> np.ndarray:
#     """
#     Превращает текст в вектор длиной 768.
#     """
#     if not text or not text.strip():
#         return np.zeros(768)
    
#     tokenizer, model = load_model()
    
#     inputs = tokenizer(
#         text,
#         return_tensors="pt",
#         truncation=True,
#         max_length=512,
#         padding=True
#     )
    
#     with torch.no_grad():
#         outputs = model(**inputs)
    
#     # Усреднение токенов с учётом маски (игнорируем паддинги)
#     attention_mask = inputs['attention_mask']
#     token_embeddings = outputs.last_hidden_state
#     masked_embeddings = token_embeddings * attention_mask.unsqueeze(-1)
#     summed = torch.sum(masked_embeddings, dim=1)
#     counts = torch.clamp(attention_mask.sum(dim=1, keepdim=True), min=1e-9)
#     mean_embedding = summed / counts
    
#     return mean_embedding.squeeze().numpy()

# def compute_cosine_similarities(query_emb: np.ndarray, book_embeddings: list) -> np.ndarray:
#     """
#     Принимает вектор запроса и список векторов книг.
#     Возвращает массив косинусной близости (от 0 до 1) для каждой книги.
#     """
#     if len(book_embeddings) == 0:
#         return np.array([])
    
#     # Преобразуем в numpy-матрицу
#     emb_matrix = np.array([emb if isinstance(emb, np.ndarray) else np.array(emb) for emb in book_embeddings])
#     query_emb = query_emb.reshape(1, -1)
#     similarities = cosine_similarity(query_emb, emb_matrix)[0]
#     return similarities
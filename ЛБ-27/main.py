import json
import os
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

THRESHOLD = 0.15

# --- Шаг 1. Загрузите документы и индекс ---
with open('knowledge.json', encoding='utf-8') as f:
    docs = json.load(f)

vec = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5))
index = vec.fit_transform([d['text'] for d in docs])
print('Документов:', len(docs), 'форма:', index.shape)

# --- Шаг 2. Найдите лучшие совпадения ---
def retrieve(question, k=2):
    scores = cosine_similarity(vec.transform([question]), index)[0]
    order = scores.argsort()[::-1][:k]
    return [(docs[i], float(scores[i])) for i in order]

def answer(question, threshold=THRESHOLD):
    hits = retrieve(question)
    if not hits or hits[0][1] < threshold:
        return 'Нет данных в базе знаний'
    doc, score = hits[0]
    return f"[{doc['id']}] {doc['text']} (score={score:.2f})"

print("\n--- Базовая проверка поиска ---")
for q in ['Как забронировать игровое место?', 'Как вернуть билет?', 'квазипиксель']:
    print(q, '->', answer(q))

# --- Шаг 3. Подготовьте контекст для генерации ---
def make_prompt(question, threshold=THRESHOLD):
    hits = retrieve(question)
    if not hits or hits[0][1] < threshold:
        return None
    context = '\n'.join(f"[{d['id']}] {d['text']}" for d, s in hits if s >= threshold)
    return ('Ответь только по контексту, укажи id источника. '
            'Если ответа нет, скажи об этом.\nКонтекст:\n' +
            context + '\nВопрос: ' + question)

prompt = make_prompt('Как вернуть билет?')
print('\n--- Контекст для LLM ---')
print(prompt)

if prompt and os.getenv('REAL_LLM') == '1':
    try:
        response = requests.post('http://127.0.0.1:11434/api/chat',
                                 json={'model': os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b'),
                                       'messages': [{'role': 'user', 'content': prompt}],
                                       'stream': False}, timeout=90)
        response.raise_for_status()
        print('\nLLM:', response.json()['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('\nLLM недоступна; используйте извлечённый текст')

# --- Задание 1. Новый документ ---
print("\n--- Выполнение Задания 1: Добавление нового документа ---")
with open('knowledge.json', encoding='utf-8') as f:
    docs = json.load(f)          # тот же самый список, что использует retrieve

docs.append({
    "id": "K7",
    "text": "Для участия в турнире нужна регистрация за 24 часа до начала."
})

with open('knowledge.json', 'w', encoding='utf-8') as f:
    json.dump(docs, f, ensure_ascii=False, indent=2)

# пересоздаём индекс по ОБНОВЛЁННОМУ docs — 7 документов, и docs тоже 7
vec = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5))
index = vec.fit_transform([d['text'] for d in docs])
print(f'Документов после добавления: {len(docs)}')

test_q1 = 'Когда нужна регистрация для турнира?'
print(f'Вопрос: "{test_q1}" -> {answer(test_q1)}')

# --- Задание 2. Таблица проверки ---
print("\n--- Выполнение Задания 2: Таблица проверки поиска ---")
test_cases = [
    ('Как забронировать игровое место?', 'K1'),
    ('Как вернуть билет?', 'K2'),
    ('Сколько стоит час игры?', 'K3'),
    ('Как оформить бронь на игру?', 'перефразированный'),
    ('Погода в Москве завтра', 'посторонний'),
]
print("Вопрос | Ожидаемый ID | Реальный результат (ID/Отказ) | Score")
print("-" * 80)
for q_text, expected in test_cases:
    hits = retrieve(q_text)
    if hits and hits[0][1] >= 0.15:
        res_id = hits[0][0]['id']
        score = hits[0][1]
        print(f"{q_text[:30]:<30} | {expected:<16} | {res_id:<25} | {score:.2f}")
    else:
        print(f"{q_text[:30]:<30} | {expected:<16} | Отказ (<0.15)           | -")

# --- Задание 3. Порог ---
print("\n--- Выполнение Задания 3: Сравнение порогов ---")
for th in [0.05, 0.15, 0.40]:
    print(f"\nПорог {th}:")
    for q in ['Как забронировать игровое место?', 'квазипиксель']:
        print(' ', q, '->', answer(q, th))
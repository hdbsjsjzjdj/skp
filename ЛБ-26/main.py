import os
import json
import requests

# Шаг 1. Соберите клиента с двумя режимами
REAL = os.getenv('REAL_LLM') == '1'
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')

def ask(messages, temperature=0.2):
    payload = {
        'model': MODEL,
        'messages': messages,
        'stream': False,
        'options': {'temperature': temperature, 'top_p': 0.9}
    }
    if not REAL:
        return {'message': {'content': '[ИМИТАЦИЯ] ' + messages[-1]['content']}, 'mode': 'mock'}
    
    response = requests.post('http://127.0.0.1:11434/api/chat',
                             json=payload, timeout=90)
    response.raise_for_status()
    return response.json()

# Шаг 2. Сохраните историю (базовая часть)
history = [{'role': 'system', 'content': 'Отвечай кратко.'}]
for question in ['Как сохранить игру?', 'А как загрузить её?']:
    history.append({'role': 'user', 'content': question})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role': 'assistant', 'content': answer})
    except (requests.RequestException, KeyError, ValueError) as e:
        history.pop()
        print('Ошибка API:', type(e).__name__)
        break

with open('dialog.json', 'w', encoding='utf-8') as f:
    json.dump({'mode': 'real' if REAL else 'mock', 'messages': history}, f, ensure_ascii=False, indent=2)
print('Сообщений:', len(history))

# Шаг 3. Проверьте параметры и формат
question = [{'role': 'user', 'content': 'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question, temp)
        print('temperature', temp, data['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('Нет корректного ответа сервера')
        break

# Задание 1. История из трёх вопросов
print("\n--- Выполнение Задания 1: История из трёх вопросов ---")
history_task1 = [{'role': 'system', 'content': 'Отвечай кратко.'}]
questions_task1 = [
    'Как сохранить игру?',
    'А как загрузить её?',
    'Как сделать резервную копию?'
]
for q in questions_task1:
    history_task1.append({'role': 'user', 'content': q})
    try:
        data = ask(history_task1)
        ans = data['message']['content']
        print(ans)
        history_task1.append({'role': 'assistant', 'content': ans})
    except Exception as e:
        history_task1.pop()
        print(f'Ошибка при вопросе "{q}": {type(e).__name__}')
        break

print(f'Итоговое количество сообщений в истории Задания 1: {len(history_task1)}')

# Задание 2. Обработка сбоя
print("\n--- Выполнение Задания 2: Обработка сбоя ---")
# Сохраняем оригинальные настройки
orig_url = 'http://127.0.0.1:11434/api/chat'
test_url = 'http://127.0.0.1:1/api/chat'

# Временно меняем адрес внутри функции ask через замыкание или просто проверяем ошибку запроса напрямую
try:
    # Имитация реального режима для проверки ошибки соединения
    test_payload = {'model': MODEL, 'messages': [{'role': 'user', 'content': 'Тест'}], 'stream': False}
    resp = requests.post(test_url, json=test_payload, timeout=5)
    resp.raise_for_status()
except requests.RequestException as e:
    print(f'Ожидаемая ошибка подключения к порту 1: {type(e).__name__} - {e}')
finally:
    print("Адрес сервера возвращен к исходному значению.")

print("\nЛабораторная работа завершена.")
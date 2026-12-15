import os
import json
import logging
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# ============ Шаг 1. Функция классификации ============
def classify(text):
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 200:
        raise ValueError('Текст: от 1 до 200 символов')
    text = text.lower()
    if 'ошиб' in text or 'завис' in text:
        return 'technical'
    if 'оплат' in text or 'билет' in text:
        return 'payment'
    return 'other'

# ============ Шаг 2. Обработчик HTTP ============
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        start = time.perf_counter()
        route = urlparse(self.path)
        status = 200
        try:
            if route.path == '/health':
                result = {'status': 'ok'}
            elif route.path == '/predict':
                text = parse_qs(route.query).get('text', [''])[0]
                result = {'category': classify(text)}
            else:
                status, result = 404, {'error': 'not found'}
        except ValueError as e:
            status, result = 400, {'error': str(e)}

        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        logging.info('status=%s ms=%.2f', status, (time.perf_counter() - start) * 1000)

# ============ Задание 1. Тесты ============
class TestClassify(unittest.TestCase):
    def test_payment_ticket(self):
        self.assertEqual(classify('Оплата билета'), 'payment')

    def test_empty_text(self):
        with self.assertRaises(ValueError):
            classify('')

    def test_length_limit(self):
        with self.assertRaises(ValueError):
            classify('a' * 201)

    def test_technical_error(self):
        self.assertEqual(classify('Ошибка игры'), 'technical')

    def test_other_category(self):
        self.assertEqual(classify('Как пройти уровень?'), 'other')

def run_tests():
    print("\n--- Задание 1. Тесты ---")
    suite = unittest.TestLoader().loadTestsFromTestCase(TestClassify)
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)

# ============ Задание 3. Docker и аудит (только печать, без файлов) ============
def run_docker_check():
    print("\n--- Задание 3. Docker и аудит ---")
    import subprocess

    docker_ok = False
    try:
        r = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=10)
        docker_ok = r.returncode == 0
        if docker_ok:
            print("Docker найден:", r.stdout.strip())
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    if docker_ok:
        print("Выполните в терминале (сервер предварительно остановите):")
        print("  docker build -t ii13-service .")
        print("  docker run --rm --name ii13-service -p 127.0.0.1:8765:8765 ii13-service")
        print("  # во втором терминале: python client.py")
        print("  docker logs ii13-service")
        print("  docker cp ii13-service:/app/logs/service.log ./docker_service.log")
        print("  docker stop ii13-service")
        print("Режим работы: Docker")
    else:
        print("Docker не установлен. Режим работы: local (без Docker).")
        print("Схема: образ (не собирается) → контейнер (не запускается) → порт 8765 только на loopback → клиент client.py")

    print("\nПроверки безопасности:")
    for name, desc in [
        ("Доступ", "Слушаем только 127.0.0.1; внешний порт закрыт"),
        ("Размер входа", "Длина текста ограничена 200 символами в classify()"),
        ("Ввод не исполняется", "Нет eval/exec/shell; текст не выполняется как код"),
        ("Лог без данных", "service.log содержит статус и ms, но НЕ текст запроса"),
        ("Настройки", "HOST/PORT/LOG_FILE через переменные окружения; секретов в коде нет"),
    ]:
        print(f"  - {name}: {desc}")

# ============ Шаг 3. Запуск сервера ============
if __name__ == '__main__':
    run_tests()
    run_docker_check()

    print("\n--- Шаг 3. Запуск сервера ---")
    logging.basicConfig(filename=os.getenv('LOG_FILE', 'service.log'),
                        level=logging.INFO, format='%(message)s')
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', '8765'))
    print(f'Service: {host}:{port}', flush=True)

    try:
        HTTPServer((host, port), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
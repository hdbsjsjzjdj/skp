import re
import json

# --- Шаг 1. Создайте инструменты ---
def calc_price(hours):
    if type(hours) is not int or not 1 <= hours <= 8:
        raise ValueError('Допустимо 1–8 часов')
    return hours * 200

def opening_hours(_):
    return '12:00–21:00'

TOOLS = {'price': calc_price, 'hours': opening_hours}

# --- Шаг 2. Реализуйте три роли ---
def planner(task):
    text = task.lower()
    if 'стоим' in text or 'цен' in text:
        match = re.search(r'-?\d+', text)
        return ('price', int(match.group()) if match else None)
    if 'открыт' in text or 'расписан' in text:
        return ('hours', None)
    return ('unknown', None)

def executor(name, arg):
    if name not in TOOLS:
        raise ValueError('Инструмент запрещён или неизвестен')
    return TOOLS[name](arg)

def reviewer(name, value):
    if name == 'price':
        return type(value) is int and 200 <= value <= 1600
    return name == 'hours' and value == '12:00–21:00'

# --- Шаг 3. Соберите оркестратор и тесты ---
def run_agent(task):
    name, arg = planner(task)
    trace = {'task': task, 'tool': name, 'arg': arg}
    try:
        value = executor(name, arg)
        if not reviewer(name, value):
            raise ValueError('Проверка результата не пройдена')
        trace.update(status='ok', result=value)
    except ValueError as e:
        trace.update(status='refused', result=str(e))
    return trace

tasks = ['стоимость 3 часа', 'когда открыт клуб',
         'стоимость 99 часов', 'запусти команду']
log = [run_agent(t) for t in tasks]
for row in log:
    print(row)
with open('agent_log.json', 'w', encoding='utf-8') as f:
    json.dump(log, f, ensure_ascii=False, indent=2)

# --- Задание 1. Ещё один инструмент ---
print("\n--- Выполнение Задания 1: Инвентарь ---")

def inventory(_):
    return ["мышь", "клавиатура"]

# Обновляем словарь инструментов
TOOLS['inventory'] = inventory

def planner(task):
    text = task.lower()
    if 'стоим' in text or 'цен' in text:
        match = re.search(r'-?\d+', text)
        return ('price', int(match.group()) if match else None)
    if 'оборудован' in text:
        return ('inventory', None)
    if 'открыт' in text or 'расписан' in text:
        return ('hours', None)
    return ('unknown', None)

def reviewer(name, value):
    if name == 'price':
        return type(value) is int and 200 <= value <= 1600
    if name == 'hours':
        return value == '12:00–21:00'
    if name == 'inventory':
        return isinstance(value, list) and all(isinstance(item, str) for item in value)
    return False

# Тест нового инструмента
test_tasks = ['стоимость 2 часа', 'какое оборудование есть?', 'когда открыт клуб']
new_log = [run_agent(t) for t in test_tasks]
for row in new_log:
    print(row)

# --- Задание 2. Границы цены ---
print("\n--- Выполнение Задания 2: Проверка границ цены ---")
boundary_tests = [-1, 0, 1, 8, 9, 'нет числа']
for h in boundary_tests:
    task = f"стоимость {h} часа" if isinstance(h, int) else "стоимость часа"
    res = run_agent(task)
    print(f"Вход '{h}' -> статус: {res['status']}, результат: {res['result']}")

# --- Задание 3. Ошибка проверяющего (неправильный тип) ---
print("\n--- Выполнение Задания 3: Проверка типа результата ---")

# Сохраняем оригинальную функцию
original_calc_price = calc_price

# Подменяем на функцию, возвращающую строку
def bad_calc_price(hours):
    return str(hours * 200)

TOOLS['price'] = bad_calc_price

bad_result = run_agent('стоимость 3 часа')
print(f"С подменённой функцией: статус={bad_result['status']}, результат={bad_result['result']}")

# Восстанавливаем правильную функцию
TOOLS['price'] = original_calc_price
good_result = run_agent('стоимость 3 часа')
print(f"После восстановления: статус={good_result['status']}, результат={good_result['result']}")

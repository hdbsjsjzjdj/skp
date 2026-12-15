import sys
import joblib

MODEL_PATH = 'model.joblib'
LABELS = {0: 'negative', 1: 'positive'}


def load_model():
    try:
        return joblib.load(MODEL_PATH)
    except FileNotFoundError:
        raise SystemExit('Сначала запустите main.py в той же папке, что predict.py')


def classify_with_probs(text, model):
    text = text.strip().lower()
    if not 1 <= len(text) <= 200:
        return 'Некорректный ввод', None

    proba = model.predict_proba([text])[0]
    probs = {LABELS[int(c)]: round(float(p), 3) for c, p in zip(model.classes_, proba)}
    pred = LABELS[int(model.predict([text])[0])]
    return pred, probs


def main():
    model = load_model()

    if '--interactive' in sys.argv:
        text = input('Сообщение: ')
        label, probs = classify_with_probs(text, model)
        print('Категория:', label)
        if probs:
            print('Вероятности:', probs)
        return

    print('--- Базовая самопроверка ---')
    for t in ['отличная игра', 'плохая игра', '']:
        label, probs = classify_with_probs(t, model)
        print(repr(t), '->', label, probs if probs else '')

    print('\n--- Проверка на 3 примерах (Задание 3) ---')
    for t in [
        'интересный сюжет и хорошая графика',
        'постоянные вылеты и лаги',
        'нормально но есть баги'
    ]:
        label, probs = classify_with_probs(t, model)
        print(repr(t), '->', label, probs if probs else '')


if __name__ == '__main__':
    main()
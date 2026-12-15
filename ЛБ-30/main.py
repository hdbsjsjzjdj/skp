import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix


# --- Шаг 1. Подготовка данных ---
df = pd.read_csv('reviews.csv', encoding='utf-8-sig')
df['text'] = df['text'].astype(str).str.strip().str.lower()
df = df.dropna(subset=['text', 'label'])
df = df[df['text'] != '']

# Проверка противоречивых меток
if (df.groupby('text')['label'].nunique() > 1).any():
    raise ValueError('Исправьте противоречивую разметку: один текст — две метки')

df = df.drop_duplicates('text')

# Проверка баланса классов
if set(df['label']) != {0, 1} or df['label'].value_counts().min() < 8:
    raise ValueError('Нужно минимум 8 примеров каждого класса')

df.to_csv('clean.csv', index=False)
print('Чистые строки:', len(df))

# --- Отладка CSV ---
print('--- Проверка CSV ---')
print('Всего строк:', len(df))
print('Классы:', df['label'].value_counts().to_dict())
print('Примеры positive:', df[df['label'] == 1]['text'].head(2).tolist())
print('Примеры negative:', df[df['label'] == 0]['text'].head(2).tolist())
print('Слова в positive:', ' '.join(df[df['label'] == 1]['text']).split()[:10])
print('Слова в negative:', ' '.join(df[df['label'] == 0]['text']).split()[:10])
print('--- Конец отладки ---')


# --- Шаг 2. Обучение и сохранение ---
Xtr, Xte, ytr, yte = train_test_split(
    df['text'], df['label'],
    test_size=0.25,
    stratify=df['label'],
    random_state=42
)

model = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 1)),
    LogisticRegression(max_iter=1000, random_state=42, C=10.0)
)
model.fit(Xtr, ytr)

pred = model.predict(Xte)
score = accuracy_score(yte, pred)
cm = confusion_matrix(yte, pred, labels=[0, 1])

result = f'Accuracy: {score:.3f}\nMatrix:\n{cm}\n'
print(result)

with open('metrics.txt', 'w', encoding='utf-8') as f:
    f.write(result)

joblib.dump(model, 'model.joblib')

cv = cross_val_score(model, df['text'], df['label'], cv=5)
print(f'CV accuracy: {cv.mean():.3f} +/- {cv.std():.3f}')
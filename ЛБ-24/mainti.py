# Шаг 1. Прочитайте набор отзывов
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, confusion_matrix

df = pd.read_csv('reviews.csv')
print(df.head(3))
print('Классы:', df['label'].value_counts().to_dict())
print('Слова:', df['text'].iloc[0].lower().split())
X_train, X_test, y_train, y_test = train_test_split(
    df['text'], df['label'], test_size=0.25,
    stratify=df['label'], random_state=42)

# Шаг 2. Постройте конвейер
pipe = make_pipeline(TfidfVectorizer(ngram_range=(1,2)),
                     LogisticRegression(max_iter=1000, random_state=42))
pipe.fit(X_train, y_train)
pred = pipe.predict(X_test)
print('Accuracy:', round(accuracy_score(y_test,pred),3))
print('Матрица:', confusion_matrix(y_test,pred,labels=[0,1]))
vec = pipe.named_steps['tfidfvectorizer']
print('Словарь:', len(vec.get_feature_names_out()))
print('Форма:', vec.transform(X_test).shape)

# Шаг 3. Испытайте на новых сообщениях
examples = ['отличная игра', 'плохая игра',
            'не плохая игра', 'ну просто гениально зависает']
for text, label, probs in zip(examples, pipe.predict(examples),
                              pipe.predict_proba(examples)):
    print(text, '->', label, 'p(1)=', round(probs[1],3))

# ===== Задание 1. Новые слова =====
# Свои вымышленные отзывы; обучающие данные не меняем
task1_examples = [
    'эпичный квест, графика на высоте, советую всем',              # позитивный
    'полный провал, тормозит и вылетает, деньги на ветер',         # негативный
    'конечно же шедевр, зависает каждую минуту, пять звёзд',       # саркастический
]
task1_marks = [1, 0, 0]   # моя разметка
print('\n--- Задание 1: новые слова ---')
for text, mark in zip(task1_examples, task1_marks):
    pred1 = pipe.predict([text])[0]
    probs1 = pipe.predict_proba([text])[0]
    print(f'разметка={mark} | {text} ->', pred1, 'p(1)=', round(probs1[1], 3))

# ===== Задание 2. Слова или пары =====
X_tr2, X_val, y_tr2, y_val = train_test_split(
    X_train, y_train, test_size=0.25,
    stratify=y_train, random_state=42)

pipe_words = make_pipeline(TfidfVectorizer(ngram_range=(1,1)),
                           LogisticRegression(max_iter=1000, random_state=42))
pipe_pairs = make_pipeline(TfidfVectorizer(ngram_range=(1,2)),
                           LogisticRegression(max_iter=1000, random_state=42))
pipe_words.fit(X_tr2, y_tr2)
pipe_pairs.fit(X_tr2, y_tr2)

print('\n--- Задание 2: слова или пары ---')
print('accuracy (1,1):', round(accuracy_score(y_val, pipe_words.predict(X_val)), 3))
print('accuracy (1,2):', round(accuracy_score(y_val, pipe_pairs.predict(X_val)), 3))
print('не плохая игра -> (1,1):', pipe_words.predict(['не плохая игра'])[0])
print('не плохая игра -> (1,2):', pipe_pairs.predict(['не плохая игра'])[0])

# ===== Задание 3. Слова вне словаря =====
print('\n--- Задание 3: слово вне словаря ---')
print('nnz:', vec.transform(['квазипиксель']).nnz)
print('pipe.predict:', pipe.predict(['квазипиксель'])[0])

# ===== Мини-челлендж (на «5») =====
print('\n--- Мини-челлендж ---')
challenge = 'сначала всё зависало, потом обновил драйвер и стало супер'
print('моя гипотеза до запуска: 1 — перевесят слова «супер» и «стало супер»')
pred_c = pipe.predict([challenge])[0]
probs_c = pipe.predict_proba([challenge])[0]
print(challenge, '->', pred_c, 'p(1)=', round(probs_c[1], 3))

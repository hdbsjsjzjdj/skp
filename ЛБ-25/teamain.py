# Шаг 1. Подготовьте свой набор для чётности
import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib

X, digit = load_digits(return_X_y=True)
X = X/16
Xs, Xr, ds, dr = train_test_split(
    X, digit, test_size=0.4, stratify=digit, random_state=42)
Xa, Xt, da, dt = train_test_split(
    Xr, dr, test_size=0.5, stratify=dr, random_state=42)
ya, yt = da%2, dt%2
print('Размеры:', len(Xs),len(Xa),len(Xt))
custom = pd.DataFrame(Xa, columns=[f'p{i}' for i in range(64)])
custom['parity'] = ya
custom.to_csv('custom_parity.csv', index=False)

# Шаг 2. Обучите исходную сеть
base = MLPClassifier(hidden_layer_sizes=(32,), max_iter=300,
                     random_state=42, early_stopping=True)
base.fit(Xs, ds)
W = base.coefs_[0].copy()
b = base.intercepts_[0].copy()
print('Форма слоя:', W.shape, b.shape)
def features(data):
    return np.maximum(0, data @ W + b)
print('Новые признаки:', features(Xa).shape)
np.savez('frozen_weights.npz', W=W, b=b)

# Шаг 3. Сравните с обучением с нуля
baseline = LogisticRegression(max_iter=1000, random_state=42)
head = LogisticRegression(max_iter=1000, random_state=42)
baseline.fit(Xa, ya)
head.fit(features(Xa), ya)
print('Без переноса:', round(accuracy_score(yt,baseline.predict(Xt)),3))
print('С переносом:', round(accuracy_score(yt,head.predict(features(Xt))),3))
joblib.dump(head, 'parity_head.joblib')
loaded = np.load('frozen_weights.npz')
assert np.array_equal(W, loaded['W'])
print('Веса сохранены')

# Задание 1. Меньше данных
b1 = LogisticRegression(max_iter=1000, random_state=42)
h1 = LogisticRegression(max_iter=1000, random_state=42)
b1.fit(Xa[:100], ya[:100])
h1.fit(features(Xa[:100]), ya[:100])
print('100 строк, без переноса:', round(accuracy_score(yt, b1.predict(Xt)), 3))
print('100 строк, с переносом:', round(accuracy_score(yt, h1.predict(features(Xt))), 3))
print('Классы в 100 строках:', np.unique(ya[:100]))

# Задание 2. MLP с нуля на адаптационной выборке
mlp_scratch = MLPClassifier(hidden_layer_sizes=(32,), max_iter=300,
                            random_state=42, early_stopping=True)
mlp_scratch.fit(Xa, ya)
print('MLP с нуля:', round(accuracy_score(yt, mlp_scratch.predict(Xt)), 3))

# Задание 3. Проверка сохранения
loaded = np.load('frozen_weights.npz')
W2, b2 = loaded['W'], loaded['b']
head_loaded = joblib.load('parity_head.joblib')

def features_loaded(data):
    return np.maximum(0, data @ W2 + b2)

pred_old = head.predict(features(Xt[:3]))
pred_new = head_loaded.predict(features_loaded(Xt[:3]))
print('Предсказания до сохранения:', pred_old)
print('Предсказания после загрузки:', pred_new)
assert np.array_equal(pred_old, pred_new)
print('Предсказания совпадают')

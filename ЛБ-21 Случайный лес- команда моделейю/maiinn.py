# Шаг 1. Разделите данные на три части
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

df = pd.read_csv('robots.csv')
X = df.drop(columns='service')
y = df['service']
X_tmp, X_test, y_tmp, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
X_train, X_val, y_train, y_val = train_test_split(
    X_tmp, y_tmp, test_size=0.25, stratify=y_tmp, random_state=42)
print('Размеры:', len(X_train), len(X_val), len(X_test))

# Шаг 2. Сравните кандидатов
models = {
    'tree': DecisionTreeClassifier(max_depth=3, random_state=42),
    'forest_10': RandomForestClassifier(n_estimators=10, max_depth=2, random_state=42),
    'forest_20': RandomForestClassifier(n_estimators=20,
        max_depth=3, random_state=42),
    'forest_80': RandomForestClassifier(n_estimators=80,
        max_depth=6, random_state=42)}
scores = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    scores[name] = accuracy_score(y_val, model.predict(X_val))
    print(name, round(scores[name], 3))
best = max(scores, key=scores.get)
print('Выбран:', best)
print('Test:', round(accuracy_score(y_test,
    models[best].predict(X_test)), 3))

# Шаг 3. Посмотрите важность признаков
forest = models['forest_80']
importance = pd.Series(forest.feature_importances_, index=X.columns)
print(importance.sort_values(ascending=False))
print('Сумма:', round(importance.sum(), 3))
importance.sort_values().plot.barh(color='teal')
plt.xlabel('Importance')
plt.tight_layout()
plt.savefig('importance.png', dpi=140)
plt.close()

# Задание 2. Переобучение
for depth in (2, None):
    m = RandomForestClassifier(n_estimators=50, max_depth=depth, random_state=42)
    m.fit(X_train, y_train)
    tr = accuracy_score(y_train, m.predict(X_train))
    va = accuracy_score(y_val, m.predict(X_val))
    print('depth', depth, 'train', round(tr, 3), 'val', round(va, 3), 'diff', round(tr - va, 3))
    
    # Задание 3. Важность признаков
least_important = 'temperature'  # из вывода Шага 3: 0.228570 — минимум
X_train3 = X_train.drop(columns=[least_important])
X_val3 = X_val.drop(columns=[least_important])

forest3 = RandomForestClassifier(n_estimators=80, max_depth=6, random_state=42)
forest3.fit(X_train3, y_train)
val3 = accuracy_score(y_val, forest3.predict(X_val3))

print('forest_80 val (исходный):', round(scores['forest_80'], 3))
print('forest_80 val (без temperature):', round(val3, 3))
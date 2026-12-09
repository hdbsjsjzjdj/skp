# Шаг 1. Подготовьте данные
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import accuracy_score, confusion_matrix

df = pd.read_csv('robots.csv')
X = df[['battery', 'temperature', 'errors']]
y = df['service']
print(df.head())
print('Классы:', y.value_counts().to_dict())
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)
print('Размеры:', len(X_train), len(X_test))

# Шаг 2. Обучите дерево и нарисуйте его
model = DecisionTreeClassifier(max_depth=3, random_state=42)
model.fit(X_train, y_train)
pred = model.predict(X_test)
plt.figure(figsize=(14, 7))
plot_tree(model, feature_names=list(X.columns),
          class_names=['normal','service'], filled=True, fontsize=9)
plt.tight_layout()
plt.savefig('tree.png', dpi=140)
plt.close()

# Шаг 3. Проверьте модель
print('Accuracy:', round(accuracy_score(y_test, pred), 3))
cm = confusion_matrix(y_test, pred, labels=[0, 1])
print('Матрица ошибок:\n', cm)
new_robot = pd.DataFrame([[20, 50, 1]], columns=X.columns)
print('Новый робот:', model.predict(new_robot)[0])

# Задание 1. Эксперимент с глубиной
X_sub, X_val, y_sub, y_val = train_test_split(
    X_train, y_train, test_size=0.25, stratify=y_train, random_state=42)

for depth in [1, 3, 6]:
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m.fit(X_sub, y_sub)
    print(f'Глубина {depth}: train={m.score(X_sub, y_sub):.3f}, '
          f'validation={m.score(X_val, y_val):.3f}')

# Задание 2. Разбор первой ошибки
pred = model.predict(X_test) 



y_true = y_test.to_numpy()

found = False
for i, (p, t) in enumerate(zip(pred, y_true)):
    if p != t:
        print('Первое неверное предсказание, позиция', i)
        print('Признаки:', X_test.iloc[i].to_dict())
        print('Правильный класс:', t, '| Прогноз:', p)
        found = True
        break
if not found:
    print('Ошибок на тесте нет.')

# Задание 3. Новые роботы
new_robots = pd.DataFrame([[90, 40, 0], [15, 85, 8]], columns=X.columns)
for row, p in zip(new_robots.values, model.predict(new_robots)):
    print(f'Робот {list(row)} -> прогноз {p}')
border = pd.DataFrame([[29, 50, 0]], columns=X.columns)
print('Пограничный робот:', model.predict(border)[0])

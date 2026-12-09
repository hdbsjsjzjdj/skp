# Шаг 1. Посмотрите на пиксели
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
import joblib

digits = load_digits()
img = digits.images[0]
print('Форма:', img.shape, 'метка:', digits.target[0])
print(img)
print('Число признаков:', img.ravel().size)

# Шаг 2. Примените фильтр
blur = img.copy()
for row in range(1,7):
    for col in range(1,7):
        patch = img[row-1:row+2, col-1:col+2]
        blur[row,col] = patch.mean()
fig, axes = plt.subplots(1,2)
for ax, a, title in zip(axes, [img,blur], ['Original','Blur']):
    ax.imshow(a, cmap='gray', vmin=0, vmax=16)
    ax.set_title(title)
    ax.axis('off')
fig.savefig('pixels.png', dpi=150)
plt.close(fig)

# Шаг 3. Обучите и проверьте распознаватель
X_train, X_test, y_train, y_test = train_test_split(
    digits.data/16, digits.target, test_size=0.25,
    stratify=digits.target, random_state=42)
model = MLPClassifier(hidden_layer_sizes=(32,), max_iter=300,
                      random_state=42, early_stopping=True)
model.fit(X_train, y_train)
pred = model.predict(X_test)
print('Accuracy:', round(accuracy_score(y_test,pred),3))
print('Матрица:', confusion_matrix(y_test,pred))
joblib.dump(model, 'digits_model.joblib')
restored = joblib.load('digits_model.joblib')
print('Первая цифра:', restored.predict(X_test[:1])[0])
wrong = np.flatnonzero(pred != y_test)
if len(wrong):
    i = wrong[0]
    plt.imshow(X_test[i].reshape(8,8), cmap='gray')
    plt.title(f'True {y_test[i]}, predicted {pred[i]}')
    plt.axis('off')
    plt.savefig('mistake.png', dpi=150)
    plt.close()

# Задание 1. Другой пиксельный пример
img8 = digits.images[8]
label8 = digits.target[8]
print('Задание 1: форма', img8.shape, 'метка записи:', label8)

blur8 = img8.copy()
for row in range(1,7):
    for col in range(1,7):
        blur8[row,col] = img8[row-1:row+2, col-1:col+2].mean()

fig, axes = plt.subplots(1,2)
for ax, a, title in zip(axes, [img8, blur8], ['Original (8)', 'Blur (8)']):
    ax.imshow(a, cmap='gray', vmin=0, vmax=16)
    ax.set_title(title)
    ax.axis('off')
fig.savefig('pixels_8.png', dpi=150)
plt.close(fig)

# Задание 2. Проверка на изменённой картинке
true_label = digits.target[0]
pred_img = model.predict((img/16).reshape(1,-1))[0]
pred_blur = model.predict((blur/16).reshape(1,-1))[0]
print('Задание 2: правильный класс', true_label)
print('Прогноз по исходной картинке:', pred_img)
print('Прогноз по сглаженной картинке:', pred_blur)

# Мини-челлендж: модель на размытых тестовых данных
X_test_blur = X_test.reshape(-1,8,8)
b = X_test_blur.copy()
for row in range(1,7):
    for col in range(1,7):
        b[:,row,col] = X_test_blur[:, row-1:row+2, col-1:col+2].mean(axis=(1,2))
pred_b = model.predict(b.reshape(len(b),-1))
print('Точность на обычных тестовых:', round(accuracy_score(y_test, pred), 3))
print('Точность на сглаженных тестовых:', round(accuracy_score(y_test, pred_b), 3))

# Задание 3. Галерея ошибок
fig, axes = plt.subplots(2,2)
axes = axes.ravel()
for ax in axes:
    ax.axis('off')
for ax, i in zip(axes, wrong[:4]):
    ax.imshow(X_test[i].reshape(8,8), cmap='gray', vmin=0, vmax=16)
    ax.set_title(f'True {y_test[i]}, pred {pred[i]}')
fig.savefig('errors.png', dpi=150)
plt.close(fig)
print('Задание 3: ошибок на тесте:', len(wrong), '| первые индексы:', wrong[:4])

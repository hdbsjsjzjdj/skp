import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.neural_network import MLPClassifier

# Шаг 1. Посчитайте один нейрон
x = np.array([3.0, 2.0])
w = np.array([0.5, -1.0])
b = 0.25
z = x @ w + b
print('z:', z, 'ReLU:', max(0, z))

# Шаг 2. Обучите вес на простом правиле
x = np.array([1., 2., 3., 4.])
y = 2*x
weight = 0.0
lr = 0.05
history = []
for epoch in range(30):
    pred = weight*x
    error = pred-y
    loss = np.mean(error**2)
    history.append(loss)
    grad = 2*np.mean(error*x)
    weight -= lr*grad
print('Вес:', round(weight, 4))
print('Loss:', history[0], '->', history[-1])
plt.plot(history, marker='.')
plt.xlabel('Epoch')
plt.ylabel('MSE')
plt.tight_layout()
plt.savefig('loss.png', dpi=140)
plt.close()

# Шаг 3. Постройте сеть для XOR
X = np.array([[0,0],[0,1],[1,0],[1,1]])
y = np.array([0,1,1,0])
net = MLPClassifier(hidden_layer_sizes=(8,), activation='tanh',
                    solver='lbfgs', max_iter=1000, random_state=42)
net.fit(X, y)
print('XOR:', net.predict(X))
print('Слои весов:', [a.shape for a in net.coefs_])

# ===== Задание 3. Архитектура =====
print('\n--- Задание 3. Архитектура ---')

# Свои данные XOR, чтобы не зависеть от имён переменных выше
X_t3 = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
y_t3 = np.array([0, 1, 1, 0])

# Вариант 1: маленькая сеть из 2 нейронов
net2 = MLPClassifier(hidden_layer_sizes=(2,), activation='tanh',
                     solver='lbfgs', max_iter=10000, random_state=1)
net2.fit(X_t3, y_t3)
print('Сеть (2,): прогноз', net2.predict(X_t3))
print('Слои весов:', [a.shape for a in net2.coefs_])
print('loss (2,):', round(net2.loss_, 4))

# Вариант 2: сеть из 8 нейронов, тот же random_state
net8 = MLPClassifier(hidden_layer_sizes=(8,), activation='tanh',
                     solver='lbfgs', max_iter=10000, random_state=1)
net8.fit(X_t3, y_t3)
print('Сеть (8,): прогноз', net8.predict(X_t3))
 
print('Слои весов:', [a.shape for a in net8.coefs_])
print('loss (8,):', round(net8.loss_, 4))

# Вариант 3: сеть из 8 нейронов + L2-регуляризация (alpha=0.1)
net8l2 = MLPClassifier(hidden_layer_sizes=(8,), activation='tanh',
                       solver='lbfgs', alpha=0.1, max_iter=10000,
                       random_state=1)
net8l2.fit(X_t3, y_t3)
print('Сеть (8,) + alpha=0.1: прогноз', net8l2.predict(X_t3))
print('Слои весов:', [a.shape for a in net8l2.coefs_])
print('loss (8,) + alpha:', round(net8l2.loss_, 4))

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

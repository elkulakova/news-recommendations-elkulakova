"""Creating news page and referred functions"""

import os
import re
import ssl

import nltk
from bottle import (TEMPLATE_PATH, abort, redirect, request, route, run,
                    template)
from nltk import word_tokenize
from nltk.corpus import stopwords
from pymorphy3 import MorphAnalyzer
from sklearn.feature_extraction.text import TfidfVectorizer

from bayes import NaiveBayesClassifier
from db import News, session
from scraputils import get_news

TEMPLATE_PATH.insert(0, os.path.dirname(__file__))
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

nltk.download("punkt_tab")
nltk.download("stopwords")


@route("/news")
def news_list():
    """fetching unlabeled news to label them"""
    s = session()
    rows = s.query(News).filter(News.label == None).all()
    return template("news_template", rows=rows)


@route("/add_label/")
def add_label():
    """function adds label that indicates degree of interest level"""
    news_id = int(request.query.id)
    label = request.query.label
    s = session()

    try:
        news_item = s.query(News).get(news_id)
        if not news_item:
            abort(404, "News not found")
        news_item.label = label
        s.commit()

    except ValueError:
        abort(400, "Invalid news ID")

    except Exception as e:
        s.rollback()
        abort(500, f"Server error: {str(e)}")

    if __name__ == "__main__":
        redirect("/news")


@route("/update_news")
def update_news():
    """Updating newsfeed"""
    new_news = get_news("https://habr.com/ru/articles/", 5)
    s = session()
    for news in new_news:
        existing = s.query(News).filter(News.author == news["author"], News.title == news["title"]).first()
        if not existing:
            news = News(title=news["title"], author=news["author"], url=news["url"], complexity=news["complexity"])
            s.add(news)
            s.commit()
    s.close()
    if __name__ == "__main__":
        redirect("/news")


@route("/classify")
def classify_news():
    """News classification"""
    s = session()
    train_set = s.query(News).filter(News.label != None).all()
    test_set = s.query(News).filter(News.label == None).all()

    if not train_set:
        s.close()
        raise ValueError("Нет размеченных данных для обучения")

    # этап чистки
    def prepare_text(data):
        # очистка и приведение к нижнему регистру
        def clean_text(text):
            text = re.sub(r"[^\w\s]", "", text)
            text = text.lower().strip()
            return text

        # токенизация
        data = [word_tokenize(clean_text(title)) for title in data]

        # лемматизация
        pymorphy3_analyzer = MorphAnalyzer()

        def lemmatize(tokens):
            return [pymorphy3_analyzer.parse(token)[0].normal_form for token in tokens]

        data = [lemmatize(title) for title in data]

        # стоп-слова
        stops = stopwords.words("russian") + stopwords.words("english")
        data = [[word for word in title if word not in stops] for title in data]

        data = [" ".join(map(str, title)) for title in data]

        return data

    x_train = prepare_text([elem.title for elem in train_set])
    y_train = [elem.label for elem in train_set]
    x_test = prepare_text([elem.title for elem in test_set])

    # делаем предсказания только по заголовкам и векторизируем
    try:
        # векторизация
        vectorizer = TfidfVectorizer(ngram_range=(1, 3))
        vect_x_train = vectorizer.fit_transform(x_train)

        feature_names = (
            vectorizer.get_feature_names_out()
        )  # тут выводятся все н-граммы в алфавитном порядке, индексы как раз отсюда берутся
        x_train_features = {
            doc_idx: {
                feature_names[col_idx]: vect_x_train[
                    doc_idx, col_idx
                ]  # тут обращаемся к векторизованным данным по индексу документа + индексу н-граммы и получаем tfidf
                for col_idx in vect_x_train[doc_idx].nonzero()[
                    1
                ]  # получаем индексы н-грамм (в словаре векторизатора), которые содержит документ
            }
            for doc_idx in range(vect_x_train.shape[0])  # получаем индексы документов
        }

        model = NaiveBayesClassifier()
        model.fit(x_train_features, y_train)

        vect_x_test = vectorizer.transform(x_test)

        feature_names = (
            vectorizer.get_feature_names_out()
        )  # тут вывоятся все н-граммы в алфавитном порядке, индексы как раз отсюда берутся
        x_test_features = {
            doc_idx: {
                feature_names[col_idx]: vect_x_test[doc_idx, col_idx]
                # тут обращаемся к векторизованным данным по индексу документа + индексу н-граммы и получаем tfidf
                for col_idx in vect_x_test[doc_idx].nonzero()[1]
                # получаем индексы н-грамм (в словаре векторизатора), которые содержит документ
            }
            for doc_idx in range(vect_x_test.shape[0])  # получаем индексы документов
        }

        result_labels = model.predict(x_test_features)

        for label, news in zip(result_labels, test_set):
            news.label = label
        s.commit()

        ordered_news = sorted(test_set, key=lambda x: {"good": 2, "maybe": 1, "never": 0}.get(x.label, 0), reverse=True)
        s.close()
        return ordered_news

    except Exception as e:
        s.rollback()
        s.close()
        print(f"Error {e}")
        raise

    finally:
        s.close()


@route("/recommendations")
def recommendations():
    """fetching recommendations feed"""
    try:
        s = session()
        if s.query(News).filter(News.label == None).all():
            classified_news = classify_news()
            return template("news_recommendations", rows=classified_news)
        s.close()

    except Exception as e:
        print(f"Ошибка в recommendations: {str(e)}")
        abort(500, "Internal Server Error")


if __name__ == "__main__":
    run(host="localhost", port=8080)

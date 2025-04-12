"""Naive Bayes Classifier class creation"""

import re
from collections import Counter
from functools import reduce
from math import log
from string import punctuation

from itertools import chain


class NaiveBayesClassifier:
    """Naive Bayes Classifier class with fit, predict and score methods"""

    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.classes = set()
        self.words_params = {}
        self.p_c = {}

    @staticmethod
    def preprocess(data):
        """Performs cleaning from digits and punctuation, makes titles lowercase"""
        clear = []
        for x in data:
            x = x.lower()
            x = re.sub(r"\d+", "", x)
            for p in punctuation:
                x = x.replace(p, "")
            x = x.strip()
            clear.append(x.split())
        return clear

    def fit(self, x_train, y_train):
        """Fit Naive Bayes classifier according to X, y."""
        # количество классов
        self.classes = set(y_train)
        # априорные вероятности классов
        self.p_c = {c: log(y_train.count(c) / len(y_train)) for c in self.classes}
        # почистим от пунктуации + в нижний регистр
        if isinstance(x_train, list):
            x_clear = self.preprocess(x_train)
            # создаем для каждого класса словарь слов с их количеством в классе
            words_per_class = {}
            for c in self.classes:
                c_n = []
                for text, label in zip(x_clear, y_train):
                    if label == c:
                        c_n.extend(text)
                words_per_class[c] = Counter(c_n)
            # количество каждого слова в корпусе в целом
            words = Counter(list(chain.from_iterable(x_clear)))
            # создаем словарь, в котором каждому слову соответствует словарь с вероятностями слова в классе определенном
            d = len(words.keys())
            for w in words.keys():
                par_dict = {}
                for c in self.classes:
                    n_ic = words_per_class[c][w]  # сколько раз слово w встречается в классе
                    n_c = sum(words_per_class[c].values())  # сколько слов в классе (с повторяющимися)
                    prob = (n_ic + self.alpha) / (n_c + self.alpha * d)
                    par_dict[c] = prob
                self.words_params[w] = par_dict
        else:
            ngrams = list(chain.from_iterable(x_train.values()))
            unique_ngrams = set(ngrams)
            ngrams_params = reduce(lambda x, y: {**x, **y}, x_train.values())

            # для каждого класса создаем словарь, который содержит все встречающиеся в нем н-граммы
            ngrams_per_class = {}
            for c in self.classes:
                c_n = []
                for x, label in zip(x_train, y_train):
                    if label == c:
                        c_n.extend(x_train[x].keys())
                ngrams_per_class[c] = Counter(c_n)

            # количество каждой н-граммы в корпусе в целом
            ngrams_count = Counter(ngrams)
            # создаем словарь, в котором каждой н-грамме соответствует словарь
            # с вероятностями н-граммы в классе определенном
            d = len(unique_ngrams)
            for n in ngrams_count.keys():
                par_dict = {}
                n_weight = ngrams_params[n]
                for c in self.classes:
                    n_ic = ngrams_per_class[c][n]  # сколько раз н-грамма n встречается в классе
                    n_c = sum(ngrams_per_class[c].values())  # сколько н-грамм в классе (с повторяющимися)
                    prob = (n_ic + self.alpha) / (n_c + self.alpha * d)
                    par_dict[c] = prob * (1 + n_weight)
                self.words_params[n] = par_dict

    def predict(self, x_test):
        """Perform classification on an array of test vectors X."""
        words = self.words_params
        prob_cl = self.p_c
        # почистим от пунктуации + в нижний регистр
        if isinstance(x_test, list):
            x_clear = self.preprocess(x_test)
            tfidf = {x: 1 for x in list(chain.from_iterable(x_clear))}
        else:
            x_clear = x_test.values()
            tfidf = reduce(lambda x, y: {**x, **y}, x_test.values())
        # делаем предсказания: рассматриваем каждый заголовок, смотрим на слова в заголовке, ищем значения для них в
        # созданном словаре в фит (если есть), логарифмируем и суммируем
        preds = []
        for title in x_clear:
            ys = dict.fromkeys(self.classes)
            for cl, val in prob_cl.items():
                y = val
                for w in title:
                    if w in words:
                        y += log(words[w][cl]) * (1 + tfidf[w])
                ys[cl] = y
            preds.append(max(ys, key=ys.get))
        return preds

    def score(self, x_test, y_test):
        """Returns the mean accuracy on the given test data and labels."""
        predictions = self.predict(x_test)
        overlap = 0
        for pred, real in zip(predictions, y_test):
            if pred == real:
                overlap += 1
        return overlap / len(y_test)

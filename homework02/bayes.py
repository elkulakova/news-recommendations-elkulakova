"""Naive Bayes Classifier class creation"""

import re
from collections import Counter
from math import log
from string import punctuation

from iteration_utilities import flatten


class NaiveBayesClassifier:
    """Naive Bayes Classifier class with fit, predict and score methods"""

    def __init__(self, alpha=1):
        self.alpha = alpha
        self.words_params = {}
        self.p_c = {}

    @staticmethod
    def preprocess(X):
        """Performs cleaning from digits and punctuation, makes titles lowercase"""
        clear = []
        full = []
        for x in X:
            x = x.lower()
            x = re.sub(r"\d+", "", x)
            for p in punctuation:
                x = x.replace(p, "")
            x = x.strip()
            clear.append(x.split())
            full.append(x)
        return clear, full

    def fit(self, X, y):
        """Fit Naive Bayes classifier according to X, y."""
        # количество классов
        classes = set(y)
        # априорные вероятности классов
        self.p_c = {c: log(y.count(c) / len(y)) for c in classes}
        # почистим от пунктуации + в нижний регистр
        x_clear, _ = self.preprocess(X)
        # создаем для каждого класса словарь слов с их количеством в классе
        words_per_class = {}
        for c in classes:
            c_n = []
            for text, label in zip(x_clear, y):
                if label == c:
                    c_n.extend(text)
            words_per_class[c] = Counter(c_n)
        # количество каждого слова в корпусе в целом
        words = Counter(list(flatten(x_clear)))
        # создаем словарь, в котором каждому слову соответствует словарь с вероятностями слова в классе определенном
        d = len(words.keys())
        for w in words.keys():
            par_dict = {}
            for c in classes:
                n_ic = words_per_class[c][w]  # сколько раз слово w встречается в классе
                n_c = sum(words_per_class[c].values())  # сколько слов в классе (с повторяющимися)
                prob = (n_ic + self.alpha) / (n_c + self.alpha * d)
                par_dict[c] = prob
            self.words_params[w] = par_dict

    def predict(self, X):
        """Perform classification on an array of test vectors X."""
        words = self.words_params
        prob_cl = self.p_c
        # почистим от пунктуации + в нижний регистр
        x_clear, _ = self.preprocess(X)
        # делаем предсказания: рассматриваем каждый заголовок, смотрим на слова в заголовке, ищем значения для них в
        # созданном словаре в фит (если есть), логарифмируем и суммируем
        preds = []
        for title in x_clear:
            ys = dict.fromkeys(prob_cl.keys())
            for cl, val in prob_cl.items():
                y = val
                for w in title:
                    if w in words:
                        y += log(words[w][cl])
                ys[cl] = y
            preds.append(max(ys, key=ys.get))
        return preds

    def score(self, X_test, y_test):
        """Returns the mean accuracy on the given test data and labels."""
        predictions = self.predict(X_test)
        overlap = 0
        for pred, real in zip(predictions, y_test):
            if pred == real:
                overlap += 1
        return overlap / len(y_test)

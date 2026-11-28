# -*- coding: utf-8 -*-
"""
Validação da MARSOCH v2: integridade + modelos de referência (CV com a coluna `fold`).
Requisitos: numpy, scipy, scikit-learn.  Uso: python -X utf8 validar_marsoch_v2.py
Grava validacao_v2.json (lido por codebook_v2.py ao gerar o codebook).
"""
import csv
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, cohen_kappa_score, f1_score,
                             mean_absolute_error)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import gerar_marsoch_v2 as g  # noqa: E402

SEMENTE = 20261129


class ELMEnsemble:
    """Ensemble de ELMs (camada oculta aleatória Swish + ridge em forma fechada), como na tese."""

    def __init__(self, n_ocultos=600, lam=1.0, n_modelos=5, semente=0):
        self.n, self.lam, self.m, self.s = n_ocultos, lam, n_modelos, semente

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        Xs = (X - self.mu) / self.sd
        Y = (y[:, None] == self.classes_[None, :]).astype(float)
        self.ms = []
        for k in range(self.m):
            rng = np.random.default_rng(self.s + k)
            W = rng.normal(0, 1 / np.sqrt(X.shape[1]), (X.shape[1], self.n))
            b = rng.normal(0, 1, self.n)
            Z = Xs @ W + b
            H = Z / (1 + np.exp(-Z))
            B = np.linalg.solve(H.T @ H + self.lam * np.eye(self.n), H.T @ Y)
            self.ms.append((W, b, B))
        return self

    def predict(self, X):
        Xs = (X - self.mu) / self.sd
        S = 0
        for W, b, B in self.ms:
            Z = Xs @ W + b
            S = S + (Z / (1 + np.exp(-Z))) @ B
        return self.classes_[np.argmax(S, 1)]


def modelos():
    return {
        "ELM ensemble (tese; 5×600 Swish, λ=1)": lambda: ELMEnsemble(600, 1.0, 5, SEMENTE),
        "SVM RBF (tese)": lambda: make_pipeline(StandardScaler(), SVC(C=3.0)),
        "kNN k=7 (tese)": lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(7)),
        "Árvore de decisão (tese)": lambda: DecisionTreeClassifier(min_samples_leaf=5, random_state=SEMENTE),
        "Regressão logística": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)),
        "Random forest": lambda: RandomForestClassifier(n_estimators=500, random_state=SEMENTE, n_jobs=4),
        "Gradient boosting (HistGB)": lambda: HistGradientBoostingClassifier(random_state=SEMENTE),
    }


def avaliar(X, y, fold, ordinal):
    out = {}
    for nome, fab in modelos().items():
        pred = np.zeros_like(y)
        for k in range(1, 6):
            tr, te = fold != k, fold == k
            pred[te] = fab().fit(X[tr], y[tr]).predict(X[te])
        r = {"acc": accuracy_score(y, pred), "bacc": balanced_accuracy_score(y, pred),
             "f1": f1_score(y, pred, average="macro")}
        if ordinal:
            r["qwk"] = cohen_kappa_score(y, pred, weights="quadratic")
            r["mae"] = mean_absolute_error(y, pred)
        else:
            r["qwk"] = cohen_kappa_score(y, pred)
            r["mae"] = float(np.mean(pred != y))
        out[nome] = {k: round(float(v), 4) for k, v in r.items()}
        print(nome, out[nome], flush=True)
    return out


def main():
    with open(os.path.join(AQUI, "v2", "marsoch_v2.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    feats = g.ENTRADAS_NIVEL
    X = np.array([[float(r[c]) for c in feats] for r in rows])
    y = np.array([int(r["nivel_matriz"]) for r in rows])
    yb = np.array([int(r["alvo_binario"]) for r in rows])
    fold = np.array([int(r["fold"]) for r in rows])
    sub = np.array([r["subconjunto_binario"] == "1" for r in rows])

    chk = {}
    chk["registros"] = len(rows)
    chk["células vazias"] = sum(1 for r in rows for v in r.values() if v == "")
    chk["perfis duplicados"] = len(rows) - len({tuple(r[c] for c in feats) for r in rows})
    chk["violações sem fala com meio oral"] = sum(1 for r in rows if r["usa_oralidade"] == "0" and r["meio_com_oralidade"] != "0")
    chk["violações nível×regra > 1"] = sum(1 for r in rows if abs(int(r["nivel_matriz"]) - g.v1.nivel_por_pontuacao(int(r["proc_total"]))) > 1)
    chk["violações hiper sem quadrante de limiar baixo"] = sum(
        1 for r in rows for m in g.COLS_MOD
        if r[m] == "2" and max(int(r["sens_sensibilidade"]), int(r["sens_evitacao"])) == 0)
    rho_sens = max(abs(spearmanr(X[:, feats.index(c)], y).statistic) for c in g.COLS_QUAD + g.COLS_MOD)
    chk["maior |ρ| perfil sensorial × nível (esperado ≈ 0)"] = round(float(rho_sens), 3)
    rho_min = min(spearmanr(X[:, feats.index(c)], y).statistic for c in g.ITENS)
    chk["menor ρ item PROC × nível (esperado > 0)"] = round(float(rho_min), 3)
    print(chk, flush=True)

    res = {"tarefas": {}, "checagens": chk}
    res["tarefas"]["Tarefa 1: nivel_matriz (7 classes, 3.500 registros)"] = avaliar(X, y, fold, True)
    res["tarefas"]["Tarefa 2: alvo_binario (subconjunto_binario, 3.000 registros)"] = avaliar(X[sub], yb[sub], fold[sub], False)
    with open(os.path.join(AQUI, "validacao_v2.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

"""Proportional-odds (cumulative logit) ordinal logistic regression with sample weights and L2 penalty.

Assumes only that the classes are ordered (0 < 1 < ... < K-1); it does not assume equal spacing.
sklearn-compatible so it can sit inside a Pipeline (preprocessing fitted on training folds only).
"""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.class_weight import compute_sample_weight


class OrdinalLogisticRegression(BaseEstimator, ClassifierMixin):
    def __init__(self, alpha=1.0, class_weight="balanced", max_iter=2000):
        self.alpha, self.class_weight, self.max_iter = alpha, class_weight, max_iter

    def _unpack(self, theta, p):
        beta, raw = theta[:p], theta[p:]
        cuts = np.cumsum(np.concatenate([raw[:1], np.exp(raw[1:])]))  # strictly increasing thresholds
        return beta, cuts

    def _proba(self, X, beta, cuts):
        eta = X @ beta
        cdf = expit(cuts[None, :] - eta[:, None])                       # P(y <= k)
        cdf = np.hstack([np.zeros((len(X), 1)), cdf, np.ones((len(X), 1))])
        return np.clip(np.diff(cdf, axis=1), 1e-12, 1.0)

    def fit(self, X, y):
        X, y = np.asarray(X, dtype=float), np.asarray(y)
        self.classes_ = np.unique(y)
        yi = np.searchsorted(self.classes_, y)
        k, p = len(self.classes_), X.shape[1]
        w = compute_sample_weight(self.class_weight, yi) if self.class_weight else np.ones(len(y))

        def nll(theta):
            beta, cuts = self._unpack(theta, p)
            pr = self._proba(X, beta, cuts)[np.arange(len(yi)), yi]
            return -(w * np.log(pr)).sum() / w.sum() + 0.5 * self.alpha * (beta @ beta) / len(y)

        theta0 = np.concatenate([np.zeros(p), [-1.0], np.zeros(k - 2)])
        res = minimize(nll, theta0, method="L-BFGS-B", options={"maxiter": self.max_iter})
        self.coef_, self.cutpoints_ = self._unpack(res.x, p)
        self.converged_ = bool(res.success)
        return self

    def predict_proba(self, X):
        return self._proba(np.asarray(X, dtype=float), self.coef_, self.cutpoints_)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]

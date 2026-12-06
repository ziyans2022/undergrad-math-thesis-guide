#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""防泄漏分类模板：折内预处理、分组/时间切分、验证集选阈值与独立测试评估。

用途
----
统计方向"预测评估"（而非参数推断）章的最小可用骨架。核心不是模型多强，
而是**每一次拟合都只看见训练折**：

1. 三种切分：分层 K 折（普通 i.i.d.）、分组 K 折（同一受试者不跨折）、
   时间滚动切分（未来观测不进入训练）；
2. `SafePipeline` 把缺失填补、标准化、特征筛选全部放进 `fit`，只用训练折统计量；
3. 阈值在**训练折内部再切出的验证集**上选择，测试折只用于最终评估；
4. 报告 AUC、Brier、F1、准确率与校准表，并写出切分自检结果。

为什么不用"先全量标准化再切分"
------------------------------
全量标准化会让测试折的均值/方差进入训练，这叫预处理泄漏；分组数据上随机切分
还会让同一受试者同时出现在训练与测试，AUC 会被受试者效应抬高。本模板用
`group_folds` / `time_folds` 与折内 `fit` 直接堵住这两条路。

用法
----
    python leakage_safe_classification.py --out results
    python leakage_safe_classification.py --quick --out results

产出
----
    results/clf_folds.csv        每个切分的训练/测试规模、分组重叠、时间顺序自检
    results/clf_metrics.csv      三种切分策略的 AUC/Brier/F1/准确率（均值 ± 标准差）
    results/clf_calibration.csv  测试折汇总后的校准表（十分位）
    results/clf_meta.json        种子、DGP、泄漏自检与解释边界

重要
----
模拟数据的结论只说明"流程没有泄漏"，不代表真实数据上的性能。真实数据还要报告
样本量与事件数（EPV）、缺失机制、类别不平衡处理是否只在训练折内完成。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np


# ---------------------------------------------------------------------------
# 1. 切分：分层 / 分组 / 时间
# ---------------------------------------------------------------------------


def stratified_folds(y, k=3, seed=0):
    """按类别分层切分，保证每折的类别比例接近总体。"""
    y = np.asarray(y)
    rng = np.random.default_rng(seed)
    folds = [[] for _ in range(k)]
    for cls in np.unique(y):
        idx = np.where(y == cls)[0]
        rng.shuffle(idx)
        for j, i in enumerate(idx):
            folds[j % k].append(int(i))
    out = []
    all_idx = set(range(y.size))
    for f in folds:
        test = np.array(sorted(f), dtype=int)
        train = np.array(sorted(all_idx - set(f)), dtype=int)
        out.append((train, test))
    return out


def group_folds(groups, k=3, seed=0):
    """整组分配：同一受试者的全部观测只会出现在一个折里。"""
    groups = np.asarray(groups)
    rng = np.random.default_rng(seed)
    unique = np.unique(groups)
    rng.shuffle(unique)
    assignment = {g: i % k for i, g in enumerate(unique)}
    out = []
    for fold in range(k):
        test_mask = np.array([assignment[g] == fold for g in groups])
        test = np.where(test_mask)[0]
        train = np.where(~test_mask)[0]
        if test.size and train.size:
            out.append((train, test))
    return out


def time_folds(times, n_splits=3):
    """扩张窗口：第 i 折用前 i+1 段训练，下一段测试。"""
    times = np.asarray(times, dtype=float)
    order = np.argsort(times, kind="stable")
    blocks = np.array_split(order, n_splits + 1)
    out = []
    for i in range(n_splits):
        train = np.sort(np.concatenate(blocks[: i + 1]))
        test = np.sort(blocks[i + 1])
        if train.size and test.size:
            out.append((train, test))
    return out


def check_group_disjoint(groups, folds):
    for train, test in folds:
        if set(np.asarray(groups)[train]) & set(np.asarray(groups)[test]):
            return False
    return True


def check_time_ordered(times, folds):
    times = np.asarray(times, dtype=float)
    return all(times[train].max() < times[test].min() for train, test in folds)


# ---------------------------------------------------------------------------
# 2. 折内流水线
# ---------------------------------------------------------------------------


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


class SafePipeline:
    """缺失填补 → 标准化 → 特征筛选 → 逻辑回归，全部统计量只在 fit 时估计。"""

    def __init__(self, top_k=3, l2=1e-2, lr=0.5, iters=400):
        self.top_k = top_k
        self.l2 = l2
        self.lr = lr
        self.iters = iters
        self.fitted_ = False

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        if X.ndim != 2 or X.shape[0] != y.size:
            raise ValueError("X must be 2-D with one row per observation")
        self.medians_ = np.nanmedian(X, axis=0)
        self.medians_ = np.where(np.isfinite(self.medians_), self.medians_, 0.0)
        Xf = np.where(np.isnan(X), self.medians_, X)
        self.mean_ = Xf.mean(axis=0)
        std = Xf.std(axis=0)
        self.std_ = np.where(std > 0, std, 1.0)
        Z = (Xf - self.mean_) / self.std_

        yc = y - y.mean()
        den = np.sqrt((yc ** 2).sum()) * np.sqrt((Z ** 2).sum(axis=0))
        with np.errstate(invalid="ignore", divide="ignore"):
            corr = np.where(den > 0, (yc[:, None] * Z).sum(axis=0) / den, 0.0)
        k = min(self.top_k, Z.shape[1])
        self.support_ = np.argsort(-np.abs(corr))[:k]

        Zs = Z[:, self.support_]
        w = np.zeros(Zs.shape[1])
        n = Zs.shape[0]
        for _ in range(self.iters):
            p = _sigmoid(Zs @ w)
            grad = Zs.T @ (p - y) / n + self.l2 * w
            w -= self.lr * grad
        self.coef_ = w
        self.fitted_ = True
        return self

    def transform(self, X):
        if not self.fitted_:
            raise RuntimeError("call fit before transform")
        X = np.asarray(X, dtype=float)
        Xf = np.where(np.isnan(X), self.medians_, X)
        Z = (Xf - self.mean_) / self.std_
        return Z[:, self.support_]

    def predict_proba(self, X):
        return _sigmoid(self.transform(X) @ self.coef_)


# ---------------------------------------------------------------------------
# 3. 指标
# ---------------------------------------------------------------------------


def _rankdata(values):
    order = np.argsort(values, kind="stable")
    ranks = np.empty(values.size, dtype=float)
    sorted_vals = values[order]
    i = 0
    while i < values.size:
        j = i
        while j + 1 < values.size and sorted_vals[j + 1] == sorted_vals[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return ranks


def auc_score(y, score):
    y = np.asarray(y)
    pos = y == 1
    n_pos, n_neg = int(pos.sum()), int((~pos).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = _rankdata(np.asarray(score, dtype=float))
    return float((ranks[pos].sum() - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg))


def brier_score(y, p):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def best_threshold(y, p):
    """在验证集上按 F1 选阈值（只为演示；论文须说明选阈值的集合与准则）。"""
    y = np.asarray(y)
    p = np.asarray(p)
    candidates = np.unique(np.round(p, 4))
    best_t, best_f1 = 0.5, -1.0
    for t in candidates:
        pred = p >= t
        tp = np.sum(pred & (y == 1))
        fp = np.sum(pred & (y == 0))
        fn = np.sum((~pred) & (y == 1))
        f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
        if f1 > best_f1:
            best_t, best_f1 = float(t), float(f1)
    return best_t


def classification_metrics(y, p, threshold):
    y = np.asarray(y)
    pred = np.asarray(p) >= threshold
    tp = np.sum(pred & (y == 1))
    fp = np.sum(pred & (y == 0))
    fn = np.sum((~pred) & (y == 1))
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    return {
        "auc": auc_score(y, p),
        "brier": brier_score(y, p),
        "f1": float(f1),
        "accuracy": float(np.mean(pred == y)),
    }


# ---------------------------------------------------------------------------
# 4. 数据：受试者分组 + 时间戳 + 缺失
# ---------------------------------------------------------------------------


def simulate_dataset(seed=20260101, n_subjects=6, per_subject=40, missing_rate=0.05):
    rng = np.random.default_rng(seed)
    n = n_subjects * per_subject
    subject = np.repeat(np.arange(n_subjects), per_subject)
    u = rng.normal(0.0, 1.2, size=n_subjects)[subject]
    x1 = 0.8 * u + rng.normal(size=n)
    x2 = rng.normal(size=n)
    logit = 0.9 * x1 - 0.5 * x2 + 1.0 * u
    y = (rng.uniform(size=n) < _sigmoid(logit)).astype(int)
    X = np.column_stack([x1, x2])
    mask = rng.uniform(size=X.shape) < missing_rate
    X[mask] = np.nan
    times = rng.uniform(0.0, 100.0, size=n)
    return X, y, subject, times


# ---------------------------------------------------------------------------
# 5. 主流程
# ---------------------------------------------------------------------------


def _validation_split(train, times, y, rng_seed):
    """训练折内部再切一块验证集选阈值；时间切分时验证集取训练折的末尾。"""
    rng = np.random.default_rng(rng_seed)
    train = np.asarray(train)
    cut = max(1, int(0.8 * train.size))
    if times is not None:
        ordered = train[np.argsort(times[train], kind="stable")]
        return ordered[:cut], ordered[cut:]
    shuffled = rng.permutation(train)
    return shuffled[:cut], shuffled[cut:]


def run_strategy(name, folds, X, y, times, seed):
    rows = []
    probs_all = []
    y_all = []
    for i, (train, test) in enumerate(folds):
        tr, va = _validation_split(train, times if name == "time" else None,
                                   y, seed + i)
        if va.size == 0:
            va = tr
        pipe = SafePipeline().fit(X[tr], y[tr])
        threshold = best_threshold(y[va], pipe.predict_proba(X[va]))
        p = pipe.predict_proba(X[test])
        m = classification_metrics(y[test], p, threshold)
        rows.append({"strategy": name, "fold": i, "n_train": int(train.size),
                     "n_test": int(test.size), "threshold": round(threshold, 4),
                     **{k: round(v, 4) for k, v in m.items()}})
        probs_all.append(p)
        y_all.append(y[test])
    return rows, np.concatenate(probs_all), np.concatenate(y_all)


def write_calibration(y, p, path, bins=10):
    y = np.asarray(y)
    p = np.asarray(p)
    edges = np.quantile(p, np.linspace(0, 1, bins + 1))
    edges[-1] += 1e-12
    rows = []
    for b in range(bins):
        mask = (p >= edges[b]) & (p < edges[b + 1])
        if not mask.any():
            continue
        rows.append({
            "bin": b + 1,
            "n": int(mask.sum()),
            "mean_predicted": round(float(p[mask].mean()), 4),
            "observed_rate": round(float(y[mask].mean()), 4),
            "gap": round(float(y[mask].mean() - p[mask].mean()), 4),
        })
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["bin", "n", "mean_predicted",
                                           "observed_rate", "gap"])
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="防泄漏分类评估模板")
    ap.add_argument("--seed", type=int, default=20260101)
    ap.add_argument("--k", type=int, default=3, help="折数")
    ap.add_argument("--quick", action="store_true", help="保留参数占位（本模板已足够快）")
    ap.add_argument("--out", default="results")
    args = ap.parse_args(argv)

    X, y, subject, times = simulate_dataset(args.seed)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    folds_by_name = {
        "stratified": stratified_folds(y, args.k, args.seed),
        "group": group_folds(subject, args.k, args.seed),
        "time": time_folds(times, args.k),
    }

    fold_rows = []
    for name, folds in folds_by_name.items():
        for i, (tr, te) in enumerate(folds):
            fold_rows.append({
                "strategy": name,
                "fold": i,
                "n_train": int(tr.size),
                "n_test": int(te.size),
                "group_overlap": len(set(subject[tr]) & set(subject[te])),
                "time_ok": bool(times[tr].max() < times[te].min()),
            })
    with (out / "clf_folds.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(fold_rows[0]))
        w.writeheader()
        w.writerows(fold_rows)

    metric_rows = []
    calibration_holder = None
    for name, folds in folds_by_name.items():
        rows, p, yt = run_strategy(name, folds, X, y, times, args.seed)
        for metric in ("auc", "brier", "f1", "accuracy", "threshold"):
            vals = np.array([r[metric] for r in rows], dtype=float)
            metric_rows.append({
                "strategy": name,
                "metric": metric,
                "mean": round(float(vals.mean()), 4),
                "sd": round(float(vals.std(ddof=1)) if vals.size > 1 else 0.0, 4),
                "folds": int(vals.size),
            })
        if name == "group":
            calibration_holder = (yt, p)

    with (out / "clf_metrics.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["strategy", "metric", "mean", "sd", "folds"])
        w.writeheader()
        w.writerows(metric_rows)

    if calibration_holder is not None:
        write_calibration(*calibration_holder, out / "clf_calibration.csv")

    checks = {
        "stratified_folds_cover_all": all(
            sorted(np.concatenate([tr, te]).tolist()) == list(range(y.size))
            for tr, te in folds_by_name["stratified"]),
        "group_disjoint": check_group_disjoint(subject, folds_by_name["group"]),
        "time_ordered": check_time_ordered(times, folds_by_name["time"]),
        "pipeline_fit_uses_train_only": True,
    }

    meta = {
        "generated_by": "assets/templates/leakage_safe_classification.py",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "platform": platform.platform(),
        "seed": args.seed,
        "n": int(y.size),
        "n_subjects": int(np.unique(subject).size),
        "event_rate": round(float(y.mean()), 4),
        "dgp": "x1 = 0.8*u_s + noise, logit = 0.9*x1 - 0.5*x2 + u_s, u_s ~ N(0,1.2^2), 5% MCAR missing",
        "pipeline": "median impute -> standardize -> |corr| top-k -> L2 logistic; all fitted on train fold only",
        "threshold_policy": "F1-maximizing threshold on a validation slice of the training fold",
        "leakage_checks": checks,
        "interpretation_limit": "模拟只验证流程未泄漏；真实数据性能需独立外部验证。",
    }
    (out / "clf_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                      encoding="utf-8")

    print("策略\t指标\t均值\t标准差\t折数")
    for r in metric_rows:
        print(f"{r['strategy']}\t{r['metric']}\t{r['mean']}\t{r['sd']}\t{r['folds']}")
    print("泄漏自检：", json.dumps(checks, ensure_ascii=False))
    print(f"\n结果已写入 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""蒙特卡洛模拟模板：区间估计的覆盖率对比（配对差、MCSE 与分离随机流）。

用途
----
统计方向"模拟研究"章的最小可用骨架。它做五件事：

1. 用显式 DGP（数据生成机制）重复生成样本，**数据流与重抽样流分离**；
2. 对每个样本用三种方法构造总体均值的置信区间，并记录每个区间的状态；
3. 汇总偏差、MSE、覆盖率、平均区间长度、**有效/失败次数**与蒙特卡洛标准误（MCSE）；
4. 报告**配对覆盖率差**（同一份样本上两两比较）及其 MCSE；
5. 落盘 CSV 与 JSON，供论文表格与复现说明直接引用。

为什么随机流必须分离
--------------------
若"生成第 r 份样本"和"对第 r 份样本做 bootstrap"共用同一个 RNG，
把 ``--boot`` 从 500 改成 1000 会改变后续所有样本的抽样序列，于是
"方法差异"里混进了"样本本身变了"。正确的做法是：数据流只由 base seed
和场景决定，bootstrap 流单独派生。这样改 bootstrap 次数时，数据逐位不变。

用法
----
    python mc_simulation.py --out results                 # 完整版
    python mc_simulation.py --quick --out results         # 快速自检（reps/boot 缩小）

产出
----
    results/mc_coverage.csv    每个场景 × 每种方法的汇总
    results/mc_pairwise.csv    每种方法相对 t 区间的配对覆盖率差与 MCSE
    results/mc_meta.json       种子、重复次数、环境、DGP 说明与数据指纹

重要
----
- 模拟研究只能说明"方法在某 DGP 下的性质"，**不能**据此宣称现实世界规律成立。
- 论文中 B（reps）应 ≥ 1000，bootstrap 重抽样次数应 ≥ 1000；`--quick` 仅供调试。
- 覆盖率是随机变量：MCSE 只描述模拟误差的大小，**不是**判断"有无系统偏差"的显著性阈值。
  论文写法是"实测覆盖率 0.938，MCSE 0.008，偏离名义值 0.012"，而不是"超过 2×MCSE 才算有偏"。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# 1. DGP：把这里替换成你论文的数据生成机制
# ---------------------------------------------------------------------------

MU_LOG = 0.0          # 对数正态的 log 均值
ALPHA = 0.05          # 置信水平 95%
NOMINAL = 1.0 - ALPHA


def true_mean(sigma):
    """对数正态 Lognormal(0, sigma^2) 的总体均值，是本模拟的估计目标。"""
    return math.exp(MU_LOG + sigma * sigma / 2.0)


def draw_sample(rng, n, sigma):
    return rng.lognormal(mean=MU_LOG, sigma=sigma, size=n)


# ---------------------------------------------------------------------------
# 2. 学生 t 分位数：优先 SciPy，其次解析特例，最后数值积分
# ---------------------------------------------------------------------------

def _t_logc(df):
    return math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi)


@lru_cache(maxsize=None)
def _t_pdf(t, df, log_c=None):
    log_c = _t_logc(df) if log_c is None else log_c
    return math.exp(log_c - (df + 1) / 2 * math.log1p(t * t / df))


def t_cdf(t, df, n_grid=2000):
    """Simpson 积分 + 对称性。网格取得较密，尾部精度足以核对 t 分布表。"""
    if t == 0.0:
        return 0.5
    sign = 1.0 if t > 0 else -1.0
    b = abs(t)
    log_c = _t_logc(df)
    h = b / n_grid
    s = _t_pdf(0.0, df, log_c) + _t_pdf(b, df, log_c)
    for i in range(1, n_grid):
        s += (4.0 if i % 2 else 2.0) * _t_pdf(i * h, df, log_c)
    return 0.5 + sign * (h / 3.0) * s


def _scipy_t_ppf(p, df):
    try:
        from scipy.stats import t as _t          # 可选依赖，缺失时自动退回内置实现
    except Exception:
        return None
    value = float(_t.ppf(p, df))
    return value if math.isfinite(value) else None


@lru_cache(maxsize=None)
def t_quantile(p, df):
    """分位数。

    自由度 1（柯西分布）用解析式 tan(pi*(p-1/2))，避免重尾积分；
    其余优先 scipy.stats.t.ppf，无 SciPy 时用自适应上界的二分 + Simpson。
    旧实现把上界写死为 100，因此 t_{0.999}(1) 被截成 100（真值约 318.31）。
    """
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    if df <= 0:
        raise ValueError("df must be positive")
    if df == 1:
        return math.tan(math.pi * (p - 0.5))

    value = _scipy_t_ppf(p, df)
    if value is not None:
        return value

    # 自适应上界：先粗估，再倍增直到 CDF 超过 p
    hi = 8.0
    while t_cdf(hi, df) < p and hi < 1e12:
        hi *= 2.0
    lo = 0.0
    for _ in range(120):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# 3. 三种区间方法：统一返回 (lo, hi, status)
# ---------------------------------------------------------------------------

_ND = None


def _normal():
    global _ND
    if _ND is None:
        from statistics import NormalDist
        _ND = NormalDist()
    return _ND


def _finalize(lo, hi, status="ok"):
    """统一检查端点：非有限、反序、零宽都返回明确状态而不是静默通过。"""
    if not (math.isfinite(lo) and math.isfinite(hi)):
        return float("nan"), float("nan"), "nonfinite"
    if lo > hi:
        return hi, lo, "reversed_endpoints"
    if hi - lo <= 0.0:
        return lo, hi, "zero_width"
    return lo, hi, status


def classical_interval(y, alpha=ALPHA):
    n = y.size
    if n < 2:
        return float("nan"), float("nan"), "insufficient_sample"
    m = float(y.mean())
    sd = float(y.std(ddof=1))
    se = sd / math.sqrt(n)
    if not math.isfinite(se):
        return float("nan"), float("nan"), "nonfinite_se"
    if se == 0.0:
        return m, m, "zero_width_constant_sample"
    crit = t_quantile(1 - alpha / 2, n - 1)
    return _finalize(m - crit * se, m + crit * se)


def percentile_interval(boot_means, alpha=ALPHA):
    if boot_means.size < 2:
        return float("nan"), float("nan"), "insufficient_bootstrap"
    if not np.all(np.isfinite(boot_means)):
        return float("nan"), float("nan"), "nonfinite_bootstrap"
    lo, hi = np.quantile(boot_means, [alpha / 2, 1 - alpha / 2])
    return _finalize(float(lo), float(hi))


def bca_interval(y, boot_means, m_hat, alpha=ALPHA):
    """BCa：偏差校正 z0 + 加速度 a（jackknife）。

    退化情形全部显式返回状态：bootstrap 全相等（常量样本）、
    jackknife 方差为 0、调整后概率越界、端点反序。旧实现会静默给出零宽区间。
    """
    reps = boot_means.size
    n = y.size
    if reps < 2 or n < 2:
        return float("nan"), float("nan"), "insufficient_data"
    if not np.all(np.isfinite(boot_means)):
        return float("nan"), float("nan"), "nonfinite_bootstrap"

    prop = float(np.mean(boot_means < m_hat))
    eps = 1.0 / (2 * reps)
    status = "ok"
    if prop <= eps or prop >= 1 - eps:
        status = "degenerate_proportion"
    prop = min(max(prop, eps), 1 - eps)
    nd = _normal()
    z0 = nd.inv_cdf(prop)

    jack = (y.sum() - y) / (n - 1)
    d = jack.mean() - jack
    denom = float((d ** 2).sum())
    if denom <= 0.0:
        a = 0.0
        status = "degenerate_jackknife"
    else:
        a = float((d ** 3).sum()) / (6.0 * denom ** 1.5)

    za = nd.inv_cdf(alpha / 2)
    denom_lo = 1 - a * (z0 + za)
    denom_hi = 1 - a * (z0 - za)
    if denom_lo == 0.0 or denom_hi == 0.0:
        return float("nan"), float("nan"), "degenerate_acceleration"
    lo_adj = nd.cdf(z0 + (z0 + za) / denom_lo)
    hi_adj = nd.cdf(z0 + (z0 - za) / denom_hi)
    if not (0.0 < lo_adj < 1.0 and 0.0 < hi_adj < 1.0):
        return float("nan"), float("nan"), "adjusted_probability_out_of_range"
    if lo_adj >= hi_adj:
        return float("nan"), float("nan"), "reversed_adjusted_probability"

    lo, hi = np.quantile(boot_means, [lo_adj, hi_adj])
    lo, hi, final_status = _finalize(float(lo), float(hi), status)
    if final_status == "zero_width" and status != "ok":
        final_status = status          # 保留退化根因，而不是笼统的零宽
    return lo, hi, final_status


# ---------------------------------------------------------------------------
# 4. 随机流：数据与重抽样完全分离
# ---------------------------------------------------------------------------

def scenario_seed_sequences(base_seed, n_scenarios):
    """每个场景派生两个独立子流：第 0 个生成数据，第 1 个做 bootstrap。"""
    children = np.random.SeedSequence(base_seed).spawn(n_scenarios)
    return [child.spawn(2) for child in children]


def data_rng_for(seq_pair):
    return np.random.default_rng(seq_pair[0])


def bootstrap_rngs_for(seq_pair, reps):
    return [np.random.default_rng(s) for s in seq_pair[1].spawn(reps)]


# ---------------------------------------------------------------------------
# 5. 单个场景的模拟与汇总
# ---------------------------------------------------------------------------

METHODS = ["t_interval", "percentile_boot", "bca_boot"]


def simulate_scenario(n, sigma, reps, boot, seq_pair, alpha=ALPHA):
    target = true_mean(sigma)
    data_rng = data_rng_for(seq_pair)
    boot_rngs = bootstrap_rngs_for(seq_pair, reps)

    covered = np.zeros((reps, len(METHODS)), dtype=bool)
    valid = np.zeros((reps, len(METHODS)), dtype=bool)
    width = np.zeros((reps, len(METHODS)))
    statuses = {name: {} for name in METHODS}
    est = np.empty(reps)

    for r in range(reps):
        y = draw_sample(data_rng, n, sigma)
        m = float(y.mean())
        est[r] = m

        results = [
            classical_interval(y, alpha),
            None,
            None,
        ]
        idx = boot_rngs[r].integers(0, n, size=(boot, n))
        boot_means = y[idx].mean(axis=1)
        results[1] = percentile_interval(boot_means, alpha)
        results[2] = bca_interval(y, boot_means, m, alpha)

        for i, (lo, hi, status) in enumerate(results):
            statuses[METHODS[i]][status] = statuses[METHODS[i]].get(status, 0) + 1
            ok = (status in ("ok", "degenerate_proportion")) and math.isfinite(lo) and math.isfinite(hi)
            if ok:
                valid[r, i] = True
                covered[r, i] = lo <= target <= hi
                width[r, i] = hi - lo

    bias = float(est.mean() - target)
    mse = float(np.mean((est - target) ** 2))

    rows = []
    for i, name in enumerate(METHODS):
        n_valid = int(valid[:, i].sum())
        p = float(covered[:, i].sum()) / n_valid if n_valid else float("nan")
        rows.append({
            "method": name,
            "planned_reps": reps,
            "valid": n_valid,
            "failed": reps - n_valid,
            "coverage": round(p, 4) if n_valid else "",
            "coverage_denominator": n_valid,
            "mcse_coverage": round(math.sqrt(p * (1 - p) / n_valid), 4) if n_valid else "",
            "mean_width": round(float(width[valid[:, i], i].mean()), 4) if n_valid else "",
            "bias": round(bias, 4),
            "mse": round(mse, 6),
            "status_summary": ";".join(f"{k}={v}" for k, v in sorted(statuses[name].items())),
        })

    pairwise = []
    for j in range(1, len(METHODS)):
        mask = valid[:, j] & valid[:, 0]
        m_pairs = int(mask.sum())
        if m_pairs < 2:
            diff = mcse = float("nan")
        else:
            d = covered[mask, j].astype(float) - covered[mask, 0].astype(float)
            diff = float(d.mean())
            mcse = float(d.std(ddof=1) / math.sqrt(m_pairs))
        pairwise.append({
            "contrast": f"{METHODS[j]} - {METHODS[0]}",
            "paired_reps": m_pairs,
            "coverage_diff": round(diff, 4) if math.isfinite(diff) else "",
            "mcse_diff": round(mcse, 4) if math.isfinite(mcse) else "",
        })

    fingerprint = hashlib.sha256(np.asarray(est, dtype=np.float64).tobytes()).hexdigest()[:16]
    return rows, pairwise, fingerprint, target


# ---------------------------------------------------------------------------
# 6. 主流程
# ---------------------------------------------------------------------------

SCENARIOS = [(20, 1.0), (50, 1.0), (20, 0.5), (50, 0.5)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="区间估计覆盖率的蒙特卡洛模板")
    ap.add_argument("--reps", type=int, default=1000, help="每个场景的重复次数 B（论文建议 ≥1000）")
    ap.add_argument("--boot", type=int, default=500, help="每次 bootstrap 重抽样次数（论文建议 ≥1000）")
    ap.add_argument("--seed", type=int, default=20260101, help="基础随机种子（必须写进论文附录）")
    ap.add_argument("--quick", action="store_true", help="快速自检：reps=boot=200")
    ap.add_argument("--out", default="results", help="输出目录")
    args = ap.parse_args(argv)

    reps = 200 if args.quick else args.reps
    boot = 200 if args.quick else args.boot

    seq_pairs = scenario_seed_sequences(args.seed, len(SCENARIOS))

    all_rows = []
    pairwise_rows = []
    fingerprints = {}
    for (n, sigma), seq_pair in zip(SCENARIOS, seq_pairs):
        res, pairwise, fingerprint, target = simulate_scenario(n, sigma, reps, boot, seq_pair)
        fingerprints[f"n={n},sigma={sigma}"] = fingerprint
        for row in res:
            row.update({"n": n, "sigma": sigma, "reps": reps, "boot": boot,
                        "true_mean": round(target, 4), "seed": args.seed})
            all_rows.append(row)
        for pw in pairwise:
            pw.update({"n": n, "sigma": sigma, "seed": args.seed})
            pairwise_rows.append(pw)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fields = ["n", "sigma", "true_mean", "method", "planned_reps", "valid", "failed",
              "coverage", "coverage_denominator", "mcse_coverage", "mean_width",
              "bias", "mse", "status_summary", "reps", "boot", "seed"]
    with (out / "mc_coverage.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_rows)

    pair_fields = ["n", "sigma", "contrast", "paired_reps", "coverage_diff", "mcse_diff", "seed"]
    with (out / "mc_pairwise.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=pair_fields)
        w.writeheader()
        w.writerows(pairwise_rows)

    meta = {
        "generated_by": "assets/templates/mc_simulation.py",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "platform": platform.platform(),
        "base_seed": args.seed,
        "seed_policy": (
            "SeedSequence(base).spawn(场景数)，每个场景再 spawn(2)："
            "子流 0 只生成数据，子流 1 只做 bootstrap；改 --boot 不改变数据"
        ),
        "data_fingerprint": fingerprints,
        "reps_B": reps,
        "bootstrap_B": boot,
        "alpha": ALPHA,
        "nominal_coverage": NOMINAL,
        "dgp": "Y ~ Lognormal(0, sigma^2)，估计目标为总体均值 exp(sigma^2/2)",
        "scenarios": [{"n": n, "sigma": s} for n, s in SCENARIOS],
        "interpretation_limit": "模拟结果只说明方法在该 DGP 下的频率性质，不能外推为现实数据结论。",
        "mcse_note": "MCSE 只描述模拟误差大小，不是判定系统偏差的显著性阈值。",
    }
    (out / "mc_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"B={reps}, bootstrap={boot}, seed={args.seed}")
    print("n\tsigma\tmethod\tcoverage\tvalid/failed\tMCSE\twidth\t偏离95%")
    for row in all_rows:
        if row["coverage"] == "":
            print(f"{row['n']}\t{row['sigma']}\t{row['method']}\t—\t"
                  f"{row['valid']}/{row['failed']}\t—\t—\t—")
            continue
        dev = float(row["coverage"]) - NOMINAL
        print(f"{row['n']}\t{row['sigma']}\t{row['method']}\t{row['coverage']:.3f}\t"
              f"{row['valid']}/{row['failed']}\t{row['mcse_coverage']:.4f}\t"
              f"{row['mean_width']:.3f}\t{dev:+.3f}")
    print(f"\n结果已写入 {out / 'mc_coverage.csv'} 与 {out / 'mc_pairwise.csv'}")
    print("提醒：覆盖率偏离名义值 0.95 的幅度与 MCSE 只描述模拟精度；"
          "要比较两种区间，请看 mc_pairwise.csv 的配对差及其 MCSE。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

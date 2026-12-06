#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""异方差线性回归模板：OLS、HC3 稳健标准误、诊断与自动三线表。

用途
----
统计方向"回归分析"章的最小可用骨架。它把一条完整的分析链放进同一份代码：

1. 数据字典与缺失处理（完整案例，记录**有效样本量**）；
2. OLS 点估计、普通标准误与 HC3 异方差稳健标准误；
3. 诊断：残差 vs 拟合值、Breusch–Pagan 检验、Cook 距离；
4. 自动生成三线表（CSV + LaTeX booktabs）；
5. 用模拟数据验证"普通 SE 与 HC3 的区间覆盖率"，说明为什么异方差下不能只看 OLS 的 SE。

DGP（把这里替换成你论文的数据）
------------------------------
    x ~ U(0, 1)
    y = 1 + 2x + sigma(x) * eps,   eps ~ N(0,1),   sigma(x) = 0.3 + 1.2x
    y 以 5% 的概率缺失（MCAR），主分析用完整案例

用法
----
    python heteroskedastic_regression.py --out results
    python heteroskedastic_regression.py --reps 500 --seed 20260101 --out results
    python heteroskedastic_regression.py --quick --out results

产出
----
    results/hetero_estimates.csv     系数、两种 SE、两种 95% CI
    results/hetero_diagnostics.json  n、缺失、BP、Cook、VIF
    results/hetero_simulation.csv    普通 SE 与 HC3 的覆盖率、MCSE、平均宽度、SE 比
    results/hetero_table.tex         可直接粘贴的三线表
    results/hetero_data_dictionary.md 数据字典
    results/hetero_meta.json         参数、种子与环境

重要
----
HC3 修正的是**标准误**，不改变点估计；它也不能修复遗漏变量、函数形式错误或
选择偏误。覆盖率模拟只说明"在该 DGP 下区间是否达到名义水平"，不能外推为
"换成真实数据也一定正确"。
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

ALPHA = 0.05
BETA0, BETA1 = 1.0, 2.0
MISSING_RATE = 0.05


# ---------------------------------------------------------------------------
# 1. 数据生成与缺失
# ---------------------------------------------------------------------------


def simulate_data(rng, n):
    x = rng.uniform(0.0, 1.0, size=n)
    sigma = 0.2 + 2.2 * x
    y = BETA0 + BETA1 * x + sigma * rng.normal(size=n)
    missing = rng.uniform(size=n) < MISSING_RATE
    y_obs = y.copy()
    y_obs[missing] = np.nan
    return x, y_obs, missing


def complete_cases(x, y):
    mask = np.isfinite(x) & np.isfinite(y)
    return x[mask], y[mask]


# ---------------------------------------------------------------------------
# 2. OLS 与两种标准误
# ---------------------------------------------------------------------------


def ols(x, y):
    X = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    xtx_inv = np.linalg.inv(X.T @ X)
    hat = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    s2 = float(resid @ resid) / (n - k)
    se_conv = np.sqrt(np.diag(s2 * xtx_inv))

    # HC3: e_i^2 / (1 - h_i)^2，对小样本与强杠杆点比 HC0/HC1 更保守
    denom = np.clip(1.0 - hat, 1e-12, None)
    omega = (resid / denom) ** 2
    meat = X.T @ (omega[:, None] * X)
    se_hc3 = np.sqrt(np.diag(xtx_inv @ meat @ xtx_inv))
    return beta, se_conv, se_hc3, resid, hat, s2, X


def normal_p(t):
    return math.erfc(abs(t) / math.sqrt(2.0))


def bp_test(resid, x):
    """Breusch–Pagan（辅助回归 e^2 ~ 1 + x），单变量时统计量 ~ chi2(1)。"""
    e2 = resid ** 2
    X = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(X, e2, rcond=None)
    fit = X @ beta
    ss_res = float(((e2 - fit) ** 2).sum())
    ss_tot = float(((e2 - e2.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    stat = e2.size * r2
    # chi2(1) 的生存函数有闭式：P(chi2_1 > s) = erfc(sqrt(s/2))
    p = math.erfc(math.sqrt(max(stat, 0.0) / 2.0))
    return float(stat), float(p), float(r2)


def cook_distance(resid, hat, s2, k=2):
    denom = k * s2 * np.clip(1.0 - hat, 1e-12, None) ** 2
    return (resid ** 2) * hat / denom


# ---------------------------------------------------------------------------
# 3. 单次拟合与表格
# ---------------------------------------------------------------------------


def fit_once(x, y):
    beta, se_conv, se_hc3, resid, hat, s2, _ = ols(x, y)
    crit = 1.959963984540054
    rows = []
    for i, name in enumerate(("intercept", "x")):
        rows.append({
            "term": name,
            "estimate": float(beta[i]),
            "se_conventional": float(se_conv[i]),
            "se_hc3": float(se_hc3[i]),
            "ci_lo_conventional": float(beta[i] - crit * se_conv[i]),
            "ci_hi_conventional": float(beta[i] + crit * se_conv[i]),
            "ci_lo_hc3": float(beta[i] - crit * se_hc3[i]),
            "ci_hi_hc3": float(beta[i] + crit * se_hc3[i]),
            "t_conventional": float(beta[i] / se_conv[i]),
            "p_conventional": normal_p(beta[i] / se_conv[i]),
            "t_hc3": float(beta[i] / se_hc3[i]),
            "p_hc3": normal_p(beta[i] / se_hc3[i]),
        })
    bp_stat, bp_p, bp_r2 = bp_test(resid, x)
    cooks = cook_distance(resid, hat, s2)
    n = x.size
    diagnostics = {
        "n_planned": int(n),
        "n_used": int(n),
        "bp_stat": bp_stat,
        "bp_p": bp_p,
        "bp_r2": bp_r2,
        "max_cook": float(cooks.max()),
        "n_cook_gt_4_over_n": int((cooks > 4.0 / n).sum()),
        "cook_threshold": 4.0 / n,
        "vif_x": 1.0,
        "residual_mean": float(resid.mean()),
        "residual_sd": float(resid.std(ddof=2)),
    }
    return rows, diagnostics


def write_three_line_table(rows, path):
    def f(v):
        return f"{v:.3f}"

    lines = [
        "% 需要 ctex 宏包；表注与正文数字必须与 hetero_estimates.csv 同源",
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{OLS estimates with conventional and HC3 standard errors}",
        "\\begin{tabular}{lrrrr}",
        "\\toprule",
        "Term & Estimate & SE (OLS) & SE (HC3) & 95\\% CI (HC3) \\\\",
        "\\midrule",
    ]
    for r in rows:
        ci = f"[{r['ci_lo_hc3']:.3f}, {r['ci_hi_hc3']:.3f}]"
        lines.append(f"{r['term']} & {f(r['estimate'])} & {f(r['se_conventional'])} & "
                     f"{f(r['se_hc3'])} & {ci} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# 4. 覆盖率模拟：普通 SE vs HC3
# ---------------------------------------------------------------------------


def coverage_simulation(reps, n, seed_sequence, alpha=ALPHA):
    rng = np.random.default_rng(seed_sequence)
    crit = 1.959963984540054
    covered = np.zeros(2)
    width = np.zeros(2)
    se_ratio = np.zeros(reps)
    valid = 0
    failed = 0

    for _ in range(reps):
        x, y_obs, _ = simulate_data(rng, n)
        x, y = complete_cases(x, y_obs)
        if x.size < 5 or np.ptp(x) == 0.0:
            failed += 1
            continue
        try:
            beta, se_conv, se_hc3, *_ = ols(x, y)
        except np.linalg.LinAlgError:
            failed += 1
            continue
        valid += 1
        lo1, hi1 = beta[1] - crit * se_conv[1], beta[1] + crit * se_conv[1]
        lo2, hi2 = beta[1] - crit * se_hc3[1], beta[1] + crit * se_hc3[1]
        covered[0] += lo1 <= BETA1 <= hi1
        covered[1] += lo2 <= BETA1 <= hi2
        width[0] += hi1 - lo1
        width[1] += hi2 - lo2
        se_ratio[valid - 1] = se_hc3[1] / se_conv[1]

    out = []
    for i, name in enumerate(("ols_conventional", "ols_hc3")):
        p = covered[i] / valid if valid else float("nan")
        out.append({
            "method": name,
            "planned_reps": reps,
            "valid_reps": valid,
            "failed_reps": failed,
            "coverage": round(p, 4) if valid else "",
            "coverage_denominator": valid,
            "mcse_coverage": round(math.sqrt(p * (1 - p) / valid), 4) if valid else "",
            "mean_width": round(width[i] / valid, 4) if valid else "",
        })
    mean_ratio = float(se_ratio[:valid].mean()) if valid else float("nan")
    return out, mean_ratio, valid, failed


# ---------------------------------------------------------------------------
# 5. 主流程
# ---------------------------------------------------------------------------


def main(argv=None):
    ap = argparse.ArgumentParser(description="异方差线性回归与 HC3 模板")
    ap.add_argument("--n", type=int, default=80, help="单次分析的样本量")
    ap.add_argument("--reps", type=int, default=500, help="覆盖率模拟的重复次数")
    ap.add_argument("--seed", type=int, default=20260101, help="基础随机种子")
    ap.add_argument("--quick", action="store_true", help="快速自检：reps=200")
    ap.add_argument("--out", default="results", help="输出目录")
    args = ap.parse_args(argv)

    reps = 200 if args.quick else args.reps
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # 单次分析：用独立子流，和模拟互不干扰
    main_seq, sim_seq = np.random.SeedSequence(args.seed).spawn(2)
    rng = np.random.default_rng(main_seq)
    x_all, y_all, missing = simulate_data(rng, args.n)
    x, y = complete_cases(x_all, y_all)

    rows, diagnostics = fit_once(x, y)
    diagnostics.update({
        "n_planned": int(args.n),
        "n_used": int(x.size),
        "n_missing": int(args.n - x.size),
        "missing_rate_observed": round(float(missing.mean()), 4),
        "missing_mechanism": "MCAR（模板设定；真实数据须说明机制并做敏感性分析）",
    })

    with (out / "hetero_estimates.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows([{k: (round(v, 6) if isinstance(v, float) else v)
                      for k, v in row.items()} for row in rows])

    (out / "hetero_diagnostics.json").write_text(
        json.dumps(diagnostics, ensure_ascii=False, indent=2), encoding="utf-8")

    write_three_line_table(rows, out / "hetero_table.tex")

    sim_rows, se_ratio, valid, failed = coverage_simulation(reps, args.n, sim_seq)
    with (out / "hetero_simulation.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sim_rows[0]))
        w.writeheader()
        w.writerows(sim_rows)

    dictionary = (
        "# 数据字典（模板）\n\n"
        "| 变量 | 类型 | 含义 | 处理 |\n|---|---|---|---|\n"
        "| `id` | 整数 | 观测编号 | 仅用于追溯 |\n"
        "| `x` | 连续 | 自变量，U(0,1) | 无缺失 |\n"
        "| `y` | 连续 | 因变量，1 + 2x + sigma(x)eps | 5% MCAR 缺失，主分析用完整案例 |\n\n"
        f"- 计划样本量 n = {args.n}，完整案例 n = {x.size}，缺失 {args.n - x.size} 条。\n"
        "- 缺失机制在模板中设为 MCAR；真实数据必须说明机制（MCAR/MAR/MNAR），"
        "并在缺失率 > 5% 时做敏感性分析。\n"
        "- 本数据由固定种子模拟生成，**不是真实调查数据**；论文中必须明确标注为模拟研究。\n"
    )
    (out / "hetero_data_dictionary.md").write_text(dictionary, encoding="utf-8")

    meta = {
        "generated_by": "assets/templates/heteroskedastic_regression.py",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "platform": platform.platform(),
        "seed": args.seed,
        "n": args.n,
        "reps": reps,
        "beta": [BETA0, BETA1],
        "dgp": "y = 1 + 2x + (0.2 + 2.2x) * N(0,1), x ~ U(0,1), 5% MCAR missing",
        "hc3_mean_se_ratio": round(se_ratio, 4),
        "simulation_valid": valid,
        "simulation_failed": failed,
        "interpretation_limit": "覆盖率模拟只说明该方法在该 DGP 下的频率性质，不能替代真实数据的诊断。",
    }
    (out / "hetero_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                         encoding="utf-8")

    print(f"n={x.size}/{args.n}（缺失 {args.n - x.size}），reps={reps}，seed={args.seed}")
    print("term\testimate\tSE(OLS)\tSE(HC3)\t95%CI(HC3)")
    for r in rows:
        print(f"{r['term']}\t{r['estimate']:.3f}\t{r['se_conventional']:.3f}\t"
              f"{r['se_hc3']:.3f}\t[{r['ci_lo_hc3']:.3f}, {r['ci_hi_hc3']:.3f}]")
    print(f"BP 统计量 {diagnostics['bp_stat']:.3f}（p={diagnostics['bp_p']:.3g}），"
          f"Cook>4/n 的点 {diagnostics['n_cook_gt_4_over_n']} 个")
    print(f"HC3/普通 SE 平均比 {se_ratio:.2f}")
    for r in sim_rows:
        print(f"{r['method']}\tcoverage={r['coverage']}\tMCSE={r['mcse_coverage']}")
    print(f"\n结果已写入 {out}")
    print("提醒：三线表数字来自 hetero_estimates.csv；正文不要手抄。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

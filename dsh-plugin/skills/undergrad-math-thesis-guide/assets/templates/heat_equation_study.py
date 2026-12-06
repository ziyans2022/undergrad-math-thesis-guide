#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一维热方程显式差分模板：空间阶、时间阶、CFL 稳定性与计算成本。

用途
----
信息与计算科学"微分方程数值解"章的最小可用骨架。它把三件事放进同一份代码：

1. **空间收敛阶**：固定极小时间步，步长 dx 减半，对照解析解看误差是否按 O(dx^2) 下降；
2. **时间收敛阶**：固定网格，dt 减半，对照**半离散解**（空间离散后对时间精确求解）
   看误差是否按 O(dt) 下降——直接对解析解比会混入空间误差，测不出时间阶；
3. **CFL 稳定性**：把 r = alpha*dt/dx^2 推过 1/2，观察数值解指数增长而不是收敛。

方程与真解
----------
    u_t = alpha u_xx,  x in (0,1),  u(0,t)=u(1,t)=0,  u(x,0)=sin(pi x)
    u(x,t) = exp(-alpha pi^2 t) sin(pi x)

显式 FTCS 格式：u_i^{n+1} = u_i^n + r (u_{i-1}^n - 2u_i^n + u_{i+1}^n)，稳定条件 r <= 1/2。

用法
----
    python heat_equation_study.py --out results
    python heat_equation_study.py --T 0.1 --alpha 1.0 --out results

产出
----
    results/heat_runs.csv    每次运行的 dx、dt、r、步数、最大模、误差、观测阶与状态
    results/heat_meta.json   参数、环境与稳定性判据说明

重要
----
"跑出来是有限数"不等于稳定。必须同时看 r、最大模是否随时间增长、以及步长减半时
误差是否按理论阶下降。论文里应同时报告误差、阶数和计算成本（步数 × 网格点数）。
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# 1. 数值格式
# ---------------------------------------------------------------------------


def initial_condition(nx):
    x = np.linspace(0.0, 1.0, nx + 1)
    u = np.sin(math.pi * x)
    u[0] = u[-1] = 0.0
    return x, u


def exact_solution(x, t, alpha):
    return math.exp(-alpha * math.pi ** 2 * t) * np.sin(math.pi * x)


def semidiscrete_solution(nx, t, alpha):
    """空间离散后对时间精确求解，用于单独度量时间离散误差。

    中心差分作用于 sin(pi x) 的特征值为
        lambda_d = 4 sin^2(pi dx / 2) / dx^2,
    半离散解为 exp(-alpha lambda_d t) sin(pi x)。
    """
    dx = 1.0 / nx
    lam = 4.0 * math.sin(math.pi * dx / 2.0) ** 2 / dx ** 2
    x = np.linspace(0.0, 1.0, nx + 1)
    u = math.exp(-alpha * lam * t) * np.sin(math.pi * x)
    u[0] = u[-1] = 0.0
    return u


def solve_explicit(nx, dt, T, alpha, blowup=1e8):
    """显式 FTCS。返回 (u, steps, max_abs, status)。"""
    dx = 1.0 / nx
    r = alpha * dt / dx ** 2
    steps = int(round(T / dt))
    x, u = initial_condition(nx)
    if not math.isfinite(r) or r <= 0.0:
        return x, u, 0, float(np.max(np.abs(u))), "invalid_ratio"

    max_abs = float(np.max(np.abs(u)))
    for _ in range(steps):
        u[1:-1] = u[1:-1] + r * (u[:-2] - 2.0 * u[1:-1] + u[2:])
        max_abs = float(np.max(np.abs(u)))
        if not math.isfinite(max_abs):
            return x, u, steps, float("inf"), "unstable"
        if max_abs > blowup:
            return x, u, steps, max_abs, "unstable"
    status = "stable" if r <= 0.5 else "cfl_violated_but_finite"
    return x, u, steps, max_abs, status


def _order(prev_err, err):
    if prev_err is None or err is None:
        return None
    if not (math.isfinite(prev_err) and math.isfinite(err)) or err <= 0.0:
        return None
    return math.log(prev_err / err) / math.log(2.0)


# ---------------------------------------------------------------------------
# 2. 三组实验
# ---------------------------------------------------------------------------


def spatial_study(T, alpha, dts=(1e-6,)):
    rows = []
    prev = None
    for nx in (10, 20, 40, 80):
        dt = dts[0]
        xs, u, steps, max_abs, status = solve_explicit(nx, dt, T, alpha)
        err = float(np.max(np.abs(u - exact_solution(xs, T, alpha))))
        rows.append({
            "study": "space",
            "nx": nx,
            "dx": 1.0 / nx,
            "dt": dt,
            "cfl_r": alpha * dt * nx * nx,
            "steps": steps,
            "max_abs": max_abs,
            "error": err,
            "reference": "exact_pde",
            "order": _order(prev, err),
            "status": status,
        })
        prev = err
    return rows


def temporal_study(T, alpha, nx=40, dts=(2e-4, 1e-4, 5e-5, 2.5e-5)):
    rows = []
    prev = None
    ref = semidiscrete_solution(nx, T, alpha)
    for dt in dts:
        xs, u, steps, max_abs, status = solve_explicit(nx, dt, T, alpha)
        err = float(np.max(np.abs(u - ref)))
        rows.append({
            "study": "time",
            "nx": nx,
            "dx": 1.0 / nx,
            "dt": dt,
            "cfl_r": alpha * dt * nx * nx,
            "steps": steps,
            "max_abs": max_abs,
            "error": err,
            "reference": "semidiscrete",
            "order": _order(prev, err),
            "status": status,
        })
        prev = err
    return rows


def cfl_study(T, alpha, nx=40, factors=(0.40, 0.50, 0.55, 0.65)):
    """把 r 从稳定区推到不稳定区，观察最大模而不是只看是否出 nan。"""
    rows = []
    dx2 = (1.0 / nx) ** 2
    for factor in factors:
        dt = factor * dx2 / alpha
        xs, u, steps, max_abs, status = solve_explicit(nx, dt, T, alpha)
        exact = exact_solution(xs, T, alpha)
        err = float(np.max(np.abs(u - exact)))
        rows.append({
            "study": "cfl",
            "nx": nx,
            "dx": 1.0 / nx,
            "dt": dt,
            "cfl_r": factor,
            "steps": steps,
            "max_abs": max_abs,
            "error": err,
            "reference": "exact_pde",
            "order": None,
            "status": status,
        })
    return rows


# ---------------------------------------------------------------------------
# 3. 落盘
# ---------------------------------------------------------------------------

FIELDS = ["study", "nx", "dx", "dt", "cfl_r", "steps", "max_abs", "error",
          "reference", "order", "status", "work"]


def _fmt(value, digits=4):
    if value is None or not math.isfinite(value):
        return ""
    return f"{value:.{digits}e}"


def _row_with_work(row):
    out = dict(row)
    out["dx"] = _fmt(row["dx"])
    out["dt"] = _fmt(row["dt"])
    out["cfl_r"] = f"{row['cfl_r']:.3f}"
    out["max_abs"] = _fmt(row["max_abs"])
    out["error"] = _fmt(row["error"])
    out["order"] = "" if row["order"] is None else f"{row['order']:.3f}"
    out["work"] = row["steps"] * (row["nx"] + 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="一维热方程显式差分实验模板")
    ap.add_argument("--T", type=float, default=0.1, help="终止时间")
    ap.add_argument("--alpha", type=float, default=1.0, help="热扩散系数")
    ap.add_argument("--out", default="results", help="输出目录")
    args = ap.parse_args(argv)

    rows = (spatial_study(args.T, args.alpha)
            + temporal_study(args.T, args.alpha)
            + cfl_study(args.T, args.alpha))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    import csv
    with (out / "heat_runs.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows([_row_with_work(r) for r in rows])

    meta = {
        "generated_by": "assets/templates/heat_equation_study.py",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "platform": platform.platform(),
        "T": args.T,
        "alpha": args.alpha,
        "scheme": "FTCS explicit, u_i^{n+1} = u_i^n + r(u_{i-1}-2u_i+u_{i+1})",
        "stability_condition": "r = alpha*dt/dx^2 <= 1/2",
        "order_note": "空间对照解析解测 O(dx^2)；时间对照半离散解测 O(dt)，避免两种误差混淆。",
        "deterministic": True,
    }
    (out / "heat_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                       encoding="utf-8")

    print("研究\tnx\tdx\tdt\tr\t步数\t最大模\t误差\t阶\t状态")
    for r in rows:
        order = "—" if r["order"] is None else "{:.2f}".format(r["order"])
        print(f"{r['study']}\t{r['nx']}\t{r['dx']:.3e}\t{r['dt']:.1e}\t{r['cfl_r']:.2f}\t"
              f"{r['steps']}\t{r['max_abs']:.3e}\t{r['error']:.3e}\t{order}\t{r['status']}")
    print(f"\n结果已写入 {out / 'heat_runs.csv'}")
    print("提醒：稳定性看 r 与最大模是否增长；收敛阶只在同一研究内相邻步长之间比较。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

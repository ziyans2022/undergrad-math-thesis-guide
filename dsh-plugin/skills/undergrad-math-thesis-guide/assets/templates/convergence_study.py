#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""求根算法公平对比模板：停止条件与实验达标条件分开记录。

用途
----
信息与计算科学方向"算法对比"章的最小可用骨架。它做四件事：

1. 在**统一停止容差、统一迭代预算、统一前向误差目标**下运行若干求根方法；
2. 把"算法为什么停"（stop_reason）与"是否达到实验目标"（achieved_target）分开记录；
3. 逐行记录近似解、残差、真误差、误差上界、求值次数与逐步轨迹；
4. 把结果写成 CSV（供论文三线表）与 JSON（供复现说明）。

为什么必须分开
--------------
``|f(x)| < tol`` 是**算法停止准则**，不是**误差保证**。在多重根或平坦区上，
残差很小而真误差仍可能远大于 tol。若把两者塞进同一列"误差"，论文会得出
"Newton 与二分法精度相当"的错误结论。本模板因此同时给出：

- ``status`` / ``stop_reason``：算法自己为什么停；
- ``true_error``：已知真解时的前向误差 |x_k - x*|；
- ``error_bound``：不依赖真解的上界（二分法为区间半宽，其余留空）；
- ``achieved_target``：是否达到**同一个**前向误差目标 target；
- ``iterations_to_target`` / ``evals_to_target``：达到该目标的实际成本。

用法
----
    python convergence_study.py --out results
    python convergence_study.py --tol 1e-10 --target 1e-8 --max-iter 300 --out results

产出
----
    results/convergence_runs.csv      每次运行的逐行结果
    results/convergence_trace.csv     逐步轨迹（可用于画 log 误差曲线）
    results/convergence_meta.json     环境、参数与运行元数据

重要
----
本脚本不调用任何"黑盒优化包"，所有公式都是可逐行核对的显式实现。
若论文尚未实际运行，请在正文对应表格标为 **[未运行]**，并保留本脚本作为可复现材料。
误差低于浮点舍入量级（约 1e-15）之后经验收敛阶是噪声，脚本会置空并说明原因，
且只使用**连续、有效、同一误差度量**的迭代点估计阶数。
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. 测例定义：把这里替换成你自己论文的方程与真解
# ---------------------------------------------------------------------------

CASES = [
    {
        "case": "x^2-2",
        "f": lambda x: x * x - 2.0,
        "df": lambda x: 2.0 * x,
        "root": math.sqrt(2.0),
        "bracket": (1.0, 2.0),
        "x0": 1.5,
        "note": "单根，Newton 理论二次收敛",
    },
    {
        "case": "(x-1)^3",
        "f": lambda x: (x - 1.0) ** 3,
        "df": lambda x: 3.0 * (x - 1.0) ** 2,
        "root": 1.0,
        "bracket": (0.5, 2.0),
        "x0": 2.0,
        "note": "三重根，Newton 退化为线性收敛；残差达标不等于误差达标",
    },
    {
        "case": "x^3-2",
        "f": lambda x: x ** 3 - 2.0,
        "df": lambda x: 3.0 * x * x,
        "root": 2.0 ** (1.0 / 3.0),
        "bracket": (1.0, 2.0),
        "x0": 1.5,
        "note": "一般非线性方程，检验方法泛用性",
    },
]

# 失败/边界用例：论文必须至少分析一个，否则属于"隐瞒失败算例"
FAILURE_CASES = [
    {
        "case": "x^2-2",
        "method": "newton",
        "f": lambda x: x * x - 2.0,
        "df": lambda x: 2.0 * x,
        "root": math.sqrt(2.0),
        "x0": 0.0,
        "note": "f'(0)=0，初值落在极值点，Newton 第一步即失效",
    },
    {
        "case": "arctan(x)",
        "method": "newton",
        "f": math.atan,
        "df": lambda x: 1.0 / (1.0 + x * x),
        "root": 0.0,
        "x0": 2.0,
        "note": "经典发散反例：|x0| 较大时 Newton 在 arctan 上振荡后发散",
    },
    {
        "case": "1e-200*(x^2+1)",
        "method": "bisection",
        "f": lambda x: 1e-200 * (x * x + 1.0),
        "df": lambda x: 2e-200 * x,
        "root": None,
        "bracket": (-1.0, 1.0),
        "x0": None,
        "note": "无实根：端点乘积会下溢为 0，必须按符号而非乘积判定区间",
    },
    {
        "case": "1e-9*(x-1)",
        "method": "secant",
        "f": lambda x: 1e-9 * (x - 1.0),
        "df": lambda x: 1e-9,
        "root": 1.0,
        "bracket": (1.05, 1.06),
        "x0": 1.05,
        "note": "初值残差已小于容差，但真误差 0.5：残差准则在此完全失效",
    },
]

EPS = 1e-14        # 视为"导数/差商下溢"的阈值，须按你的问题量纲调整
BLOWUP = 1e8       # 迭代点超过该量级判为发散（按需调整）


# ---------------------------------------------------------------------------
# 2. 统一记录结构
# ---------------------------------------------------------------------------

def _point(k, x, fx, f_evals, df_evals, error, bound=None, step=None):
    return {
        "k": k,
        "x": x,
        "fx": fx,
        "f_evals": f_evals,
        "df_evals": df_evals,
        "error": error,          # 真误差（已知真解）或代理步长；None 表示不可得
        "bound": bound,          # 不依赖真解的误差上界；None 表示该方法给不出
        "step": step,
    }


def _record(method, status, stop_reason, iterations, f_evals, df_evals, trace, note=""):
    last = trace[-1] if trace else None
    return {
        "method": method,
        "status": status,
        "stop_reason": stop_reason,
        "iterations": iterations,
        "f_evals": f_evals,
        "df_evals": df_evals,
        "trace": trace,
        "x_final": last["x"] if last else None,
        "residual": last["fx"] if last else None,
        "true_error": last["error"] if last else None,
        "error_bound": last["bound"] if last else None,
        "note": note,
    }


# ---------------------------------------------------------------------------
# 3. 三种方法：统一签名，统一返回 status / stop_reason / trace
# ---------------------------------------------------------------------------

def bisection(f, a, b, tol, max_iter, root=None):
    """二分法：误差上界取区间半宽，是不依赖真解的可靠度量。

    端点判定用**符号比较**，不用 fa*fb：后者在 |f| 很小（如 1e-200）时会下溢为 0，
    把"同号无根"误判成"有根可二分"。
    """
    fa, fb = f(a), f(b)
    evals = 2
    if not (math.isfinite(fa) and math.isfinite(fb)):
        return _record("bisection", "invalid", "non_finite_endpoint", 0, evals, 0, [],
                       "端点函数值非有限")
    if fa == 0.0:
        return _record("bisection", "converged", "exact_root", 0, evals, 0,
                       [_point(0, a, fa, evals, 0, 0.0, bound=0.0)])
    if fb == 0.0:
        return _record("bisection", "converged", "exact_root", 0, evals, 0,
                       [_point(0, b, fb, evals, 0, 0.0, bound=0.0)])
    if (fa > 0.0) == (fb > 0.0):
        return _record("bisection", "no_bracket", "same_sign_endpoints", 0, evals, 0, [],
                       "端点同号，无法二分（注意：乘积下溢也会造成假同号）")

    trace = []
    width = b - a
    for k in range(1, max_iter + 1):
        mid = a + 0.5 * width
        fm = f(mid)
        evals += 1
        bound = 0.5 * width
        err = abs(mid - root) if root is not None else None
        trace.append(_point(k, mid, fm, evals, 0, err, bound=bound))
        if fm == 0.0:
            return _record("bisection", "converged", "exact_root", k, evals, 0, trace)
        if (fm > 0.0) != (fa > 0.0):
            b, fb = mid, fm
        else:
            a, fa = mid, fm
        width *= 0.5
        if bound < tol:
            return _record("bisection", "converged", "bracket_tol", k, evals, 0, trace)
    return _record("bisection", "max_iter", "iteration_budget", max_iter, evals, 0, trace)


def newton(f, df, x0, tol, max_iter, root=None):
    """Newton 法：显式区分 converged / singular / stagnated / diverged。

    收敛判定放在**更新之后**，因此"最后一步正好落到根上"不会被记成 max_iter。
    """
    x = float(x0)
    fx = f(x)
    evals = 1
    d_evals = 0
    if not math.isfinite(fx):
        return _record("newton", "diverged", "non_finite_f", 0, evals, 0, [], "f 出现 inf/nan")
    if fx == 0.0:
        return _record("newton", "converged", "exact_root", 0, evals, 0,
                       [_point(0, x, fx, evals, 0, 0.0)])

    trace = []
    for k in range(1, max_iter + 1):
        dfx = df(x)
        d_evals += 1
        if not math.isfinite(dfx) or abs(dfx) < EPS:
            status = "singular" if k == 1 else "stagnated"
            reason = "singular_derivative" if status == "singular" else "derivative_underflow"
            hint = ("导数奇异，第一步即失效" if status == "singular"
                    else "导数下溢，迭代无法继续下降（多重根典型表现）")
            return _record("newton", status, reason, k - 1, evals, d_evals, trace, hint)

        x_prev = x
        x = x_prev - fx / dfx
        if not math.isfinite(x) or abs(x) > BLOWUP:
            trace.append(_point(k, x, float("nan"), evals, d_evals, float("inf"),
                                step=abs(fx / dfx)))
            return _record("newton", "diverged", "iterate_overflow", k, evals, d_evals,
                           trace, "迭代点溢出，判定发散")

        fx = f(x)
        evals += 1
        err = abs(x - root) if root is not None else abs(x - x_prev)
        trace.append(_point(k, x, fx, evals, d_evals, err, step=abs(x - x_prev)))

        if fx == 0.0 or (err is not None and err == 0.0):
            return _record("newton", "converged", "exact_root", k, evals, d_evals, trace)
        if x == x_prev:
            return _record("newton", "stagnated", "no_progress", k, evals, d_evals,
                           trace, "浮点停滞：更新步为 0，继续迭代不会改变结果")
        if abs(fx) < tol:
            return _record("newton", "converged", "residual_tol", k, evals, d_evals, trace)
    return _record("newton", "max_iter", "iteration_budget", max_iter, evals, d_evals, trace)


def secant(f, x0, x1, tol, max_iter, root=None):
    """割线法：每步只需 1 次 f 求值，用于讨论"求值成本 vs 收敛阶"的权衡。

    初值点的残差可能已小于 tol。此时必须报告**真误差**：把误差写成 0
    会让论文误以为该方法在该例上精确到机器精度。
    """
    x_prev, x_cur = float(x0), float(x1)
    f_prev, f_cur = f(x_prev), f(x_cur)
    evals = 2
    if not (math.isfinite(f_prev) and math.isfinite(f_cur)):
        return _record("secant", "diverged", "non_finite_f", 0, evals, 0, [], "初值 f 非有限")
    trace = []
    if f_cur == 0.0:
        return _record("secant", "converged", "exact_root", 0, evals, 0,
                       [_point(0, x_cur, f_cur, evals, 0, 0.0 if root is None else abs(x_cur - root))])
    if abs(f_cur) < tol:
        # 初值残差已达标就停：这是"残差准则"，不是误差保证。真误差照实记录。
        err = abs(x_cur - root) if root is not None else abs(x_cur - x_prev)
        trace.append(_point(0, x_cur, f_cur, evals, 0, err))
        return _record("secant", "converged", "residual_tol_initial", 0, evals, 0, trace,
                       "初值残差已小于容差，未做任何迭代")

    for k in range(1, max_iter + 1):
        denom = f_cur - f_prev
        if abs(denom) < EPS:
            return _record("secant", "singular", "secant_denominator", k - 1, evals, 0, trace,
                           "差商分母≈0")
        x_new = x_cur - f_cur * (x_cur - x_prev) / denom
        if not math.isfinite(x_new) or abs(x_new) > BLOWUP:
            trace.append(_point(k, x_new, float("nan"), evals, 0, float("inf"),
                                step=abs(x_new - x_cur)))
            return _record("secant", "diverged", "iterate_overflow", k, evals, 0, trace,
                           "迭代点溢出，判定发散")

        f_new = f(x_new)
        evals += 1
        err = abs(x_new - root) if root is not None else abs(x_new - x_cur)
        trace.append(_point(k, x_new, f_new, evals, 0, err, step=abs(x_new - x_cur)))
        x_prev, f_prev, x_cur, f_cur = x_cur, f_cur, x_new, f_new

        if f_new == 0.0 or (err is not None and err == 0.0):
            return _record("secant", "converged", "exact_root", k, evals, 0, trace)
        if x_cur == x_prev:
            return _record("secant", "stagnated", "no_progress", k, evals, 0, trace,
                           "浮点停滞：更新步为 0")
        if abs(f_cur) < tol:
            return _record("secant", "converged", "residual_tol", k, evals, 0, trace)
    return _record("secant", "max_iter", "iteration_budget", max_iter, evals, 0, trace)


# ---------------------------------------------------------------------------
# 4. 经验收敛阶：只看连续、有效、同一误差度量的点
# ---------------------------------------------------------------------------

def empirical_eoc(errors, floor=1e-14, indices=None):
    """用末尾**连续**的三个有效误差估计 p。

        p ≈ ln(e_{k+1}/e_k) / ln(e_k/e_{k-1})

    旧实现先删掉低于 floor 的点再取最后三个，等于跨过被删除的迭代点求商，
    会把两段不同精度的误差拼成一个虚假的高阶。现在从末尾向前扫描，遇到
    非有限、低于 floor 或不再下降就截断，只用截断后仍在序列中相邻的点。

    返回 (p, reliable, reason)。
    """
    n = len(errors)
    if n < 3:
        return None, False, "insufficient_points"
    if indices is None:
        indices = list(range(n))

    usable_end = n - 1
    while usable_end >= 0:
        e = errors[usable_end]
        if e is None or not math.isfinite(e) or e <= floor:
            usable_end -= 1
            continue
        break
    if usable_end < 2:
        return None, False, "insufficient_points"

    start = usable_end
    while start > 0:
        e_hi, e_lo = errors[start - 1], errors[start]
        if (e_hi is None or e_lo is None
                or not (math.isfinite(e_hi) and math.isfinite(e_lo))
                or e_hi <= floor or e_lo <= floor
                or not e_lo < e_hi
                or not _adjacent(indices, start - 1, start)):
            break
        start -= 1

    if usable_end - start + 1 < 3:
        return None, False, "non_contiguous_or_insufficient"

    e0, e1, e2 = errors[usable_end - 2], errors[usable_end - 1], errors[usable_end]
    p = math.log(e2 / e1) / math.log(e1 / e0)
    if not (math.isfinite(p) and -1.0 < p < 5.0):
        return None, False, "out_of_range"
    return p, True, "ok"


def _adjacent(indices, i, j):
    """两个误差点在原始迭代序列中是否相邻（允许整除步或浮点纪元差异）。"""
    return indices[j] == indices[i] + 1


# ---------------------------------------------------------------------------
# 5. 主流程：跑用例、落盘
# ---------------------------------------------------------------------------

FIELDS = [
    "case", "method", "status", "stop_reason", "iterations",
    "f_evals", "df_evals", "total_evals",
    "x_final", "residual", "true_error", "error_bound",
    "achieved_target", "iterations_to_target", "evals_to_target",
    "eoc", "eoc_note", "note", "diagnosis",
]


def _fmt(value, digits=3):
    if value is None or not math.isfinite(value):
        return ""
    return f"{value:.{digits}e}"


def _fmt_x(value):
    if value is None or not math.isfinite(value):
        return ""
    return f"{value:.12g}"


def _target_metrics(result, target):
    """按**同一个前向误差目标**计算达标与否及达标成本。"""
    trace = result["trace"]
    for point in trace:
        # 有可靠上界先用上界（不依赖真解），否则用真误差
        measure = point["bound"] if point["bound"] is not None else point["error"]
        if measure is None or not math.isfinite(measure):
            continue
        if measure <= target:
            return True, point["k"], point["f_evals"] + point["df_evals"]
    if not trace:
        return None, None, None
    last = trace[-1]
    measure = last["bound"] if last["bound"] is not None else last["error"]
    if measure is None:
        return None, None, None
    return False, None, None


def _row(case, method, r, floor, tol, target, note=""):
    indices = [p["k"] for p in r["trace"]]
    # 误差度量：能用真误差就用真误差；否则用上界；两者都无（无真解的迭代法）用步长代理
    if r["trace"] and all(p["bound"] is not None for p in r["trace"]):
        series = [p["bound"] for p in r["trace"]]
    elif any(p["error"] is not None for p in r["trace"]):
        series = [p["error"] for p in r["trace"]]
    else:
        series = [p["step"] for p in r["trace"]]
    p, reliable, reason = empirical_eoc(series, floor, indices)

    achieved, iters_to_target, evals_to_target = _target_metrics(r, target)
    if achieved is None:
        achieved_label = "unknown"
    else:
        achieved_label = "yes" if achieved else "no"

    diag = r["note"]
    if r["status"] == "converged" and achieved is False:
        hint = (f"算法按 {r['stop_reason']} 停止，但未达到统一误差目标 {target:g}；"
                "停止准则与实验达标条件不等价，不能与其他方法直接比精度")
        diag = f"{diag}；{hint}" if diag else hint
    if r["status"] in ("singular", "stagnated"):
        hint = "未收敛到目标，报告其失败原因而不是填入误差数字"
        diag = f"{diag}；{hint}" if diag else hint

    return {
        "case": case,
        "method": method,
        "status": r["status"],
        "stop_reason": r["stop_reason"],
        "iterations": r["iterations"],
        "f_evals": r["f_evals"],
        "df_evals": r["df_evals"],
        "total_evals": r["f_evals"] + r["df_evals"],
        "x_final": _fmt_x(r["x_final"]),
        "residual": _fmt(r["residual"]),
        "true_error": _fmt(r["true_error"]),
        "error_bound": _fmt(r["error_bound"]),
        "achieved_target": achieved_label,
        "iterations_to_target": "" if iters_to_target is None else iters_to_target,
        "evals_to_target": "" if evals_to_target is None else evals_to_target,
        "eoc": _fmt(p) if reliable else "",
        "eoc_note": reason,
        "note": note,
        "diagnosis": diag,
    }


def _run_case(case):
    a, b = case["bracket"]
    return [
        ("bisection", bisection(case["f"], a, b, case.get("_tol"), case.get("_max_iter"),
                                case["root"])),
        ("newton", newton(case["f"], case["df"], case["x0"], case.get("_tol"),
                          case.get("_max_iter"), case["root"])),
        ("secant", secant(case["f"], a, b, case.get("_tol"), case.get("_max_iter"),
                          case["root"])),
    ]


def _trace_rows(case_name, method, result):
    out = []
    for p in result["trace"]:
        out.append({
            "case": case_name,
            "method": method,
            "k": p["k"],
            "x": _fmt_x(p["x"]),
            "fx": _fmt(p["fx"]),
            "error": _fmt(p["error"]),
            "error_bound": _fmt(p["bound"]),
            "step": _fmt(p["step"]),
            "f_evals": p["f_evals"],
            "df_evals": p["df_evals"],
        })
    return out


def run_suite(tol, max_iter, eoc_floor, target=None, trace_rows=None):
    if target is None:
        target = tol
    rows = []
    for case in CASES:
        case = dict(case, _tol=tol, _max_iter=max_iter)
        for method, r in _run_case(case):
            rows.append(_row(case["case"], method, r, eoc_floor, tol, target, case["note"]))
            if trace_rows is not None:
                trace_rows.extend(_trace_rows(case["case"], method, r))

    for case in FAILURE_CASES:
        case = dict(case, _tol=tol, _max_iter=max_iter)
        method = case["method"]
        if method == "bisection":
            a, b = case["bracket"]
            r = bisection(case["f"], a, b, tol, max_iter, case["root"])
        elif method == "secant":
            a, b = case["bracket"]
            r = secant(case["f"], a, b, tol, max_iter, case["root"])
        else:
            r = newton(case["f"], case["df"], case["x0"], tol, max_iter, case["root"])
        label = f"{method}_edge"
        rows.append(_row(case["case"], label, r, eoc_floor, tol, target, case["note"]))
        if trace_rows is not None:
            trace_rows.extend(_trace_rows(case["case"], label, r))
    return rows


TRACE_FIELDS = ["case", "method", "k", "x", "fx", "error", "error_bound", "step",
                "f_evals", "df_evals"]


def write_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def write_trace(traces, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=TRACE_FIELDS)
        writer.writeheader()
        writer.writerows(traces)


def write_meta(path, tol, max_iter, eoc_floor, target):
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        "generated_by": "assets/templates/convergence_study.py",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "float_machine_eps": sys.float_info.epsilon,
        "stop_tol": tol,
        "target_error": target,
        "max_iter": max_iter,
        "eoc_floor": eoc_floor,
        "random_seed": None,
        "deterministic": True,
        "criteria_note": "stop_tol 是算法停止准则；target_error 是实验达标的前向误差目标，两者不可混用。",
        "warning": "误差低于 1e-15 量级时经验收敛阶不可信，脚本自动置空而非强行报数。",
    }
    path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="求根算法公平对比模板")
    ap.add_argument("--tol", type=float, default=1e-10,
                    help="统一停止容差（默认 1e-10；过紧会让 Newton 两三步结束，EOC 无样本）")
    ap.add_argument("--target", type=float, default=None,
                    help="统一前向误差目标（默认与 --tol 相同；达标成本按此目标计算）")
    ap.add_argument("--max-iter", type=int, default=200, help="统一迭代预算")
    ap.add_argument("--eoc-floor", type=float, default=1e-14,
                    help="低于该误差不再用于估计 EOC（默认 1e-14，即机器精度附近）")
    ap.add_argument("--out", default="results", help="输出目录")
    args = ap.parse_args(argv)
    target = args.tol if args.target is None else args.target

    traces = []
    rows = run_suite(args.tol, args.max_iter, args.eoc_floor, target, traces)
    out = Path(args.out)
    write_csv(rows, out / "convergence_runs.csv")
    write_trace(traces, out / "convergence_trace.csv")
    write_meta(out / "convergence_meta.json", args.tol, args.max_iter, args.eoc_floor, target)

    print("算例\t方法\t状态\t停止原因\t步数\tf求值\t总求值\t真误差\t达标")
    for r in rows:
        print(f"{r['case']}\t{r['method']}\t{r['status']}\t{r['stop_reason']}\t"
              f"{r['iterations']}\t{r['f_evals']}\t{r['total_evals']}\t"
              f"{r['true_error'] or '—'}\t{r['achieved_target']}")
    print(f"\n结果已写入 {out / 'convergence_runs.csv'}")
    print(f"提醒：停止容差 {args.tol:g} 与误差目标 {target:g} 是两件事；"
          "论文表格请引用 true_error 与 achieved_target 两列。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

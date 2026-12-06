import csv
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Run template scripts with -E (ignore PYTHON* env vars) rather than -I:
# -I also disables the user site-packages, so numpy installed with
# `pip install --user` became invisible and the template tests errored.
PY = [sys.executable, "-E"]

try:
    import numpy  # noqa: F401
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
needs_numpy = unittest.skipUnless(HAS_NUMPY, "numpy not installed (pip install -r requirements.txt)")
sys.path.insert(0, str(ROOT / "scripts"))
from quality_gate import difficulty, review, lint, audit, DIFFICULTY, REVIEW, MAJORS


def uniform(n):
    return dict.fromkeys(DIFFICULTY, n)


def read_csv(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


class DifficultyTests(unittest.TestCase):
    def test_minimum(self):
        r = difficulty(uniform(1))
        self.assertEqual((r["score"], r["level"]), ("1.00", "L1"))

    def test_exact_18(self):
        s = uniform(2)
        s["materials"] = 1
        r = difficulty(s)
        self.assertEqual(r["score"], "1.80")
        self.assertEqual(r["level"], "L2")

    def test_below_18(self):
        s = uniform(2)
        s["knowledge"] = 1
        self.assertEqual(difficulty(s)["level"], "L1")

    def test_exact_3(self):
        self.assertEqual(difficulty(uniform(3))["level"], "L3")

    def test_exact_4(self):
        r = difficulty(uniform(4))
        self.assertEqual(r["level"], "L4")
        self.assertEqual(len(r["high_risk_dimensions"]), 5)

    def test_maximum(self):
        self.assertEqual(difficulty(uniform(5))["score"], "5.00")

    def test_feasible(self):
        self.assertTrue(difficulty(uniform(2), "feasible")["default_recommended"])

    def test_blocked(self):
        self.assertFalse(difficulty(uniform(2), "blocked")["default_recommended"])

    def test_unknown(self):
        self.assertFalse(difficulty(uniform(2), "unknown")["default_recommended"])

    def test_high_risk_dimensions(self):
        s = uniform(2)
        s["workload"] = 4
        self.assertEqual(difficulty(s)["high_risk_dimensions"], ["workload"])

    def test_invalid_value(self):
        for v in (0, 6, True, 2.5, "2"):
            with self.subTest(v=v), self.assertRaises(ValueError):
                difficulty(uniform(v))

    def test_missing(self):
        with self.assertRaises(ValueError):
            difficulty({"knowledge": 2})

    def test_extra(self):
        with self.assertRaises(ValueError):
            difficulty(dict(uniform(2), extra=1))

    def test_invalid_feasibility(self):
        with self.assertRaises(ValueError):
            difficulty(uniform(2), "maybe")


class ReviewTests(unittest.TestCase):
    def test_perfect(self):
        r = review(REVIEW, "full")
        self.assertEqual(r["grade"], "excellent")
        self.assertEqual(r["warnings"], [])
        self.assertNotIn("major", r)

    def test_boundaries(self):
        for target, label in [
            (90, "excellent"), (89, "good"), (80, "good"), (79, "average"),
            (70, "average"), (69, "pass"), (60, "pass"), (59, "fail"), (0, "fail"),
        ]:
            remaining = target
            s = {}
            for k, cap in REVIEW.items():
                s[k] = min(cap, remaining)
                remaining -= s[k]
            with self.subTest(target=target):
                self.assertEqual(review(s, "full")["grade"], label)

    def test_blockers_override_grade_and_echo(self):
        for b in ("critical_math_error", "fabrication", "unsupported_central_claim"):
            with self.subTest(b=b):
                r = review(REVIEW, "full", [b])
                self.assertEqual(r["status"], "blocked")
                self.assertIsNone(r["grade"])
                self.assertEqual(r["blockers"], [b])

    def test_pending(self):
        r = review(REVIEW, "full", pending=True)
        self.assertEqual(r["status"], "pending")
        self.assertTrue(r["pending"])

    def test_blocked_and_pending_both_preserved(self):
        r = review({}, "partial", ["fabrication"], True)
        self.assertEqual(r["status"], "blocked")
        self.assertTrue(r["pending"])
        self.assertEqual(r["blockers"], ["fabrication"])
        self.assertTrue(any("pending=True" in w for w in r["warnings"]))

    def test_partial(self):
        r = review({"math": 16, "depth": 14, "format": None}, "partial")
        self.assertEqual((r["score"], r["denominator"], r["status"], r["grade"]), (30, 40, "partial", None))

    def test_incomplete_full_warns(self):
        r = review({"math": 20}, "full")
        self.assertEqual(r["status"], "partial")
        self.assertTrue(any("downgraded" in w for w in r["warnings"]))

    def test_complete_partial(self):
        self.assertEqual(review(REVIEW)["status"], "partial")

    def test_zero_not_missing(self):
        self.assertEqual(review({"math": 0})["denominator"], 20)

    def test_empty(self):
        self.assertIsNone(review({})["score"])

    def test_major_focus_attached(self):
        for m in MAJORS:
            with self.subTest(major=m):
                r = review({"math": 18}, major=m)
                self.assertEqual(r["major"], m)
                self.assertGreaterEqual(len(r["major_focus"]), 3)

    def test_invalid_major(self):
        with self.assertRaises(ValueError):
            review({"math": 18}, major="physics")

    def test_overflow(self):
        with self.assertRaises(ValueError):
            review({"math": 21})

    def test_negative(self):
        with self.assertRaises(ValueError):
            review({"math": -1})

    def test_bool(self):
        with self.assertRaises(ValueError):
            review({"math": True})

    def test_invalid_key(self):
        with self.assertRaises(ValueError):
            review({"x": 1})

    def test_invalid_blocker(self):
        with self.assertRaises(ValueError):
            review({}, blockers=["rumor"])


class LintTests(unittest.TestCase):
    def test_clean_markdown(self):
        md = (
            "# 论文标题\n\n## 摘要\n本文研究线性同余方程的解结构。\n\n"
            "## Abstract\nThis thesis studies linear congruences.\n\n"
            "## 正文\n### 1.1 背景\n具体结果见表 1。\n\n表 1 算法对比\n"
        )
        r = lint(md)
        self.assertEqual(r["status"], "clean")
        self.assertEqual(r["issue_count"], 0)
        self.assertEqual(r["abstracts"]["zh_chars"], 14)
        self.assertEqual(r["abstracts"]["en_words"], 5)
        self.assertEqual(r["undefined_zh_fig_tabs"], [])
        self.assertEqual(r["unused_zh_fig_tabs"], [])

    def test_placeholders_and_heading_jumps(self):
        md = "# 标题\n### 跳级小节\n此处 [待核验] 且 TODO 补图。\n```\n#### 代码块内不算跳级\n```\n"
        r = lint(md)
        self.assertEqual(r["status"], "needs_attention")
        self.assertEqual(len(r["placeholders"]), 2)
        self.assertEqual(len(r["heading_jumps"]), 1)
        self.assertEqual(r["heading_jumps"][0]["to"], 3)

    def test_zh_figure_table_mismatch(self):
        md = (
            "# 正文\n"
            "如图 3-1 所示，误差下降明显，具体数据见表 2.1。\n\n"
            "图 3-1 误差收敛曲线\n"
            "表 2.2 未被引用的附录表\n"
        )
        r = lint(md)
        self.assertEqual(r["status"], "needs_attention")
        self.assertEqual(r["undefined_zh_fig_tabs"], ["表2.1"])
        self.assertEqual(r["unused_zh_fig_tabs"], ["表2.2"])

    def test_major_advisories(self):
        r_edu = lint("本章给出完整教学设计，实验班成绩显著提升。", major="math-education")
        self.assertEqual(r_edu["status"], "clean")
        self.assertEqual(len(r_edu["advisories"]), 2)

        r_ics = lint("采用随机初始化的迭代算法进行数值实验。", major="information-computing")
        self.assertEqual(len(r_ics["advisories"]), 2)

        r_stat = lint("回归结果显示变量 X 导致 Y 上升（p < 0.05）。", major="statistics")
        self.assertEqual(len(r_stat["advisories"]), 2)

    def test_latex_labels_refs_and_bib(self):
        tex = (
            "\\section{引言}\n"
            "\\subsubsection{跳级}\n"
            "见式\\eqref{eq:good}与定理\\ref{thm:missing}，参考\\cite[p.2]{knuth1997, missing2025}。\n"
            "% \\ref{thm:commented}\n"
            "\\label{eq:good}\n"
            "\\label{eq:unused}\n"
        )
        bib = "@book{knuth1997, title={TAOCP}}\n@article{unused2020, title={Unused}}\n"
        r = lint(tex, bib_text=bib)
        self.assertEqual(r["status"], "needs_attention")
        self.assertEqual(r["undefined_refs"], ["thm:missing"])
        self.assertEqual(r["unused_labels"], ["eq:unused"])
        self.assertEqual(r["missing_bib_keys"], ["missing2025"])
        self.assertEqual(r["unused_bib_keys"], ["unused2020"])
        self.assertEqual(len(r["heading_jumps"]), 1)

    def test_cli_lint_with_major(self):
        with tempfile.TemporaryDirectory() as td:
            draft = Path(td) / "draft.tex"
            bib = Path(td) / "refs.bib"
            draft.write_text("\\section{Intro}\nSee \\cite{a2024} and \\ref{sec:1}\\label{sec:1}.\n", encoding="utf-8")
            bib.write_text("@article{a2024, title={Demo}}\n", encoding="utf-8")
            cmd = [
                sys.executable, str(ROOT / "scripts/quality_gate.py"),
                "lint", str(draft), "--bib", str(bib), "--major", "statistics",
            ]
            out = subprocess.run(cmd, capture_output=True, text=True, check=True)
            res = json.loads(out.stdout)
            self.assertEqual(res["status"], "clean")
            self.assertEqual(res["major"], "statistics")


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)
        (self.dir / "mc.csv").write_text(
            "n,sigma,coverage,bias\n20,1.0,0.84,-0.0334\n50,1.0,0.885,-0.0121\n",
            encoding="utf-8")
        (self.dir / "meta.json").write_text('{"tol": 1e-10, "reps": 1000}', encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def test_rounding_is_accepted(self):
        r = audit("偏差为 -0.033。", [str(self.dir / "mc.csv")])
        self.assertEqual(r["status"], "clean")
        self.assertEqual(r["matched"], 1)

    def test_percent_token_matches_proportion(self):
        r = audit("覆盖率为 84.0%。", [str(self.dir / "mc.csv")])
        self.assertEqual(r["status"], "clean")

    def test_mismatch_reports_line_and_token(self):
        draft = "第一行无关。\n覆盖率为 0.847，明显偏高。\n"
        r = audit(draft, [str(self.dir / "mc.csv")])
        self.assertEqual(r["status"], "needs_attention")
        self.assertEqual(len(r["unmatched"]), 1)
        self.assertEqual(r["unmatched"][0]["line"], 2)
        self.assertEqual(r["unmatched"][0]["token"], "0.847")

    def test_integers_skipped_by_default(self):
        draft = "样本量 20，重复 1000 次，章节 3.1，年份 2024。\n"
        r = audit(draft, [str(self.dir / "mc.csv")])
        self.assertEqual(r["checked"], 0)  # 3.1 是章节号，按前缀跳过
        r2 = audit(draft, [str(self.dir)], include_integers=True)
        self.assertEqual(r2["status"], "clean")
        self.assertEqual(r2["checked"], 2)  # 20 与 1000 命中；3.1 与年份被跳过

    def test_directory_and_json_input(self):
        r = audit("容差取 1e-10，重复 1000 次。", [str(self.dir)])
        self.assertEqual(r["status"], "clean")
        self.assertEqual(len(r["result_files"]), 1)

    def test_no_numbers_in_results(self):
        empty = self.dir / "empty.csv"
        empty.write_text("a,b\nx,y\n", encoding="utf-8")
        r = audit("结果 0.5。", [str(empty)])
        self.assertEqual(r["status"], "no_results")

    def test_code_fence_is_ignored(self):
        draft = "```\n0.123456\n```\n真实值 0.84。\n"
        r = audit(draft, [str(self.dir / "mc.csv")])
        self.assertEqual(r["status"], "clean")
        self.assertEqual(r["checked"], 1)


class AdvisorySynonymTests(unittest.TestCase):
    def test_improvement_synonyms_trigger_education_advisory(self):
        for phrase in ("成绩明显提高", "成绩大幅改善", "效果显著增强"):
            with self.subTest(phrase=phrase):
                r = lint(f"实验班{phrase}。", major="math-education")
                self.assertTrue(any("实证" in a for a in r["advisories"]))

    def test_negated_causal_is_not_flagged(self):
        r = lint("回归结果不能说明因果关系，仅作相关描述（p 值见下表）。", major="statistics")
        self.assertFalse(any("因果" in a for a in r["advisories"]))

    def test_causal_claim_still_flagged(self):
        r = lint("变量 X 导致因变量 Y 上升。", major="statistics")
        self.assertTrue(any("因果" in a for a in r["advisories"]))

    def test_pvalue_with_ci_not_flagged(self):
        r = lint("p < 0.01，并给出 95% 置信区间 [0.2, 0.9]。", major="statistics")
        self.assertFalse(any("p 值" in a for a in r["advisories"]))

    def test_stop_criterion_synonyms(self):
        r = lint("采用迭代算法进行数值实验，收敛判据设为残差小于容差。", major="information-computing")
        self.assertFalse(any("停止准则" in a for a in r["advisories"]))


class LatexNumberingTests(unittest.TestCase):
    def test_caption_and_label_resolve_manual_numbering(self):
        tex = (
            "\\documentclass{article}\n\\begin{document}\n\\section{实验}\n"
            "如图 3-1 所示，误差下降，具体数据见表 3-2。\n"
            "\\begin{figure}\\caption{误差收敛曲线}\\label{fig:3-1}\\end{figure}\n"
            "\\end{document}\n"
        )
        r = lint(tex)
        self.assertTrue(r["latex_mode"])
        self.assertEqual(r["undefined_zh_fig_tabs"], [])
        self.assertEqual(r["status"], "clean")
        self.assertEqual(len(r["numbering_hints"]), 1)
        self.assertIn("表3-2", r["numbering_hints"][0])

    def test_caption_body_number_is_recognized(self):
        tex = "\\section{结果}\n见图 4-2。\n\\begin{figure}\\caption{图 4-2 残差图}\\end{figure}\n"
        r = lint(tex)
        self.assertEqual(r["numbering_hints"], [])
        self.assertEqual(r["undefined_zh_fig_tabs"], [])

    def test_markdown_with_math_env_stays_markdown(self):
        md = (
            "# 正文\n"
            "$$\n\\begin{aligned} a &= b \\\\ c &= d \\end{aligned}\n$$\n"
            "见图 2-1，注意此处没有对应图表。\n"
        )
        r = lint(md)
        self.assertFalse(r["latex_mode"])
        self.assertEqual(r["undefined_zh_fig_tabs"], ["图2-1"])
        self.assertEqual(r["status"], "needs_attention")


@needs_numpy
class TemplateTests(unittest.TestCase):
    def test_convergence_template_runs(self):
        script = ROOT / "assets" / "templates" / "convergence_study.py"
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([*PY, str(script), "--out", td],
                           check=True, capture_output=True, text=True)
            with open(Path(td) / "convergence_runs.csv", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 13)  # 3 算例 × 3 方法 + 4 边界用例
            statuses = {r["status"] for r in rows}
            self.assertTrue({"converged", "singular", "diverged", "no_bracket"} <= statuses)
            newton = [r for r in rows if r["method"] == "newton" and r["case"] == "x^2-2"][0]
            self.assertAlmostEqual(float(newton["eoc"]), 2.0, places=2)
            for col in ("stop_reason", "x_final", "residual", "true_error",
                        "error_bound", "achieved_target", "iterations_to_target"):
                self.assertIn(col, newton)
            meta = json.loads((Path(td) / "convergence_meta.json").read_text(encoding="utf-8"))
            self.assertTrue(meta["deterministic"])
            self.assertEqual(meta["stop_tol"], meta["target_error"])
            trace = read_csv(Path(td) / "convergence_trace.csv")
            self.assertGreater(len(trace), 50)

    def test_mc_template_runs_and_is_reproducible(self):
        script = ROOT / "assets" / "templates" / "mc_simulation.py"
        with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
            for td in (td1, td2):
                subprocess.run([*PY, str(script), "--quick",
                                "--seed", "7", "--out", td],
                               check=True, capture_output=True, text=True)
            a = (Path(td1) / "mc_coverage.csv").read_text(encoding="utf-8")
            b = (Path(td2) / "mc_coverage.csv").read_text(encoding="utf-8")
            self.assertEqual(a, b)
            rows = list(csv.DictReader(a.splitlines()))
            self.assertEqual(len(rows), 12)  # 4 场景 × 3 方法
            for r in rows:
                self.assertGreaterEqual(float(r["coverage"]), 0.0)
                self.assertLessEqual(float(r["coverage"]), 1.0)
                self.assertGreater(float(r["mcse_coverage"]), 0.0)
                self.assertEqual(int(r["valid"]) + int(r["failed"]), int(r["reps"]))
                self.assertEqual(int(r["coverage_denominator"]), int(r["valid"]))
            self.assertTrue((Path(td1) / "mc_pairwise.csv").is_file())

    def test_t_minus_quantile_matches_table(self):
        sys.path.insert(0, str(ROOT / "assets" / "templates"))
        try:
            import mc_simulation
            self.assertAlmostEqual(mc_simulation.t_quantile(0.975, 19), 2.0930, places=4)
            self.assertAlmostEqual(mc_simulation.t_quantile(0.975, 49), 2.0096, places=4)
            self.assertAlmostEqual(mc_simulation.t_quantile(0.999, 1), 318.3088, places=3)
        finally:
            sys.path.pop(0)


class ConvergenceCriteriaTests(unittest.TestCase):
    """验收回归 1：停止准则满足 ≠ 达到统一误差目标。"""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "assets" / "templates"))
        import convergence_study
        cls.cs = convergence_study

    @classmethod
    def tearDownClass(cls):
        sys.path.pop(0)

    def test_residual_stop_but_target_missed_is_reported(self):
        r = self.cs.newton(lambda x: (x - 1) ** 3, lambda x: 3 * (x - 1) ** 2,
                           2.0, 1e-10, 200, root=1.0)
        self.assertEqual(r["status"], "converged")
        self.assertEqual(r["stop_reason"], "residual_tol")
        self.assertGreater(abs(r["trace"][-1]["error"]), 1e-6)
        row = self.cs._row("c", "newton", r, 1e-14, 1e-10, 1e-10, "")
        self.assertEqual(row["achieved_target"], "no")
        self.assertIn("不等价", row["diagnosis"])

    def test_same_target_for_bisection_is_achieved(self):
        r = self.cs.bisection(lambda x: x * x - 2, 1.0, 2.0, 1e-10, 200,
                              root=2 ** 0.5)
        row = self.cs._row("c", "bisection", r, 1e-14, 1e-10, 1e-10, "")
        self.assertEqual(row["achieved_target"], "yes")
        self.assertLessEqual(r["trace"][-1]["bound"], 1e-10)

    def test_bisection_bracket_uses_sign_not_product(self):
        r = self.cs.bisection(lambda x: 1e-200 * (x * x + 1), -1.0, 1.0, 1e-10, 200)
        self.assertEqual(r["status"], "no_bracket")
        self.assertEqual(r["stop_reason"], "same_sign_endpoints")

    def test_secant_initial_residual_reports_true_error(self):
        r = self.cs.secant(lambda x: 1e-9 * (x - 1), 1.05, 1.06, 1e-10, 200, root=1.0)
        self.assertEqual(r["stop_reason"], "residual_tol_initial")
        self.assertAlmostEqual(r["trace"][-1]["error"], 0.06, places=6)
        row = self.cs._row("c", "secant", r, 1e-14, 1e-10, 1e-10, "")
        self.assertEqual(row["achieved_target"], "no")

    def test_newton_final_step_exact_root_is_not_max_iter(self):
        r = self.cs.newton(lambda x: x - 2, lambda x: 1.0, 3.0, 1e-10, 1, root=2.0)
        self.assertEqual(r["status"], "converged")
        self.assertEqual(r["stop_reason"], "exact_root")
        self.assertEqual(r["iterations"], 1)

    def test_eoc_does_not_skip_removed_points(self):
        p, reliable, reason = self.cs.empirical_eoc([1e-1, 1e-14, 1e-2, 1e-3])
        self.assertIsNone(p)
        self.assertFalse(reliable)
        self.assertIn(reason, ("non_contiguous_or_insufficient", "insufficient_points"))


@needs_numpy
class MonteCarloCriteriaTests(unittest.TestCase):
    """验收回归 2：改 bootstrap 次数不得改变数据样本。"""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "assets" / "templates"))
        import mc_simulation
        cls.mc = mc_simulation

    @classmethod
    def tearDownClass(cls):
        sys.path.pop(0)

    def test_bootstrap_count_does_not_change_data(self):
        script = ROOT / "assets" / "templates" / "mc_simulation.py"
        with tempfile.TemporaryDirectory() as td5, tempfile.TemporaryDirectory() as td10:
            for td, boot in ((td5, "5"), (td10, "10")):
                subprocess.run([*PY, str(script), "--quick",
                                "--boot", boot, "--seed", "11", "--out", td],
                               check=True, capture_output=True, text=True)
            meta5 = json.loads((Path(td5) / "mc_meta.json").read_text(encoding="utf-8"))
            meta10 = json.loads((Path(td10) / "mc_meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta5["data_fingerprint"], meta10["data_fingerprint"])
            rows5 = [r for r in read_csv(Path(td5) / "mc_coverage.csv")
                     if r["method"] == "t_interval"]
            rows10 = [r for r in read_csv(Path(td10) / "mc_coverage.csv")
                      if r["method"] == "t_interval"]
            self.assertEqual(rows5, rows10)

    def test_bca_constant_sample_reports_status(self):
        import numpy as np
        y = np.full(30, 2.0)
        boot = np.full(50, 2.0)
        lo, hi, status = self.mc.bca_interval(y, boot, 2.0)
        self.assertEqual((lo, hi), (2.0, 2.0))
        self.assertIn(status, ("degenerate_proportion", "zero_width", "degenerate_jackknife"))

    def test_pairwise_file_has_paired_difference(self):
        script = ROOT / "assets" / "templates" / "mc_simulation.py"
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([*PY, str(script), "--quick",
                            "--seed", "3", "--out", td],
                           check=True, capture_output=True, text=True)
            rows = read_csv(Path(td) / "mc_pairwise.csv")
            self.assertEqual(len(rows), 8)  # 4 场景 × 2 个对照
            for r in rows:
                self.assertIn("coverage_diff", r)
                self.assertIn("mcse_diff", r)
                self.assertLessEqual(int(r["paired_reps"]), 200)


class AuditKeyedTests(unittest.TestCase):
    """验收回归 3：错行/错列必须定位到具体文件、行号与列名。"""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.dir = Path(self.td.name)
        (self.dir / "coverage.csv").write_text(
            "method,coverage,mcse\nA,0.910,0.0090\nB,0.950,0.0070\n",
            encoding="utf-8")

    def tearDown(self):
        self.td.cleanup()

    def test_swapped_row_reports_line_and_column(self):
        draft = "A 的覆盖率为 0.95。\n"
        r = audit(draft, [str(self.dir / "coverage.csv")], keyed=True)
        self.assertEqual(r["status"], "needs_attention")
        entry = r["unmatched"][0]
        self.assertEqual(entry["key"], "A")
        self.assertEqual(entry["line"], 1)
        self.assertEqual(len(entry["found_in"]), 1)
        self.assertEqual(entry["found_in"][0]["key"], "B")
        self.assertEqual(entry["found_in"][0]["column"], "coverage")
        self.assertEqual(entry["found_in"][0]["row"], 3)
        self.assertIn("coverage", entry["diagnosis"])
        self.assertIn("A", entry["diagnosis"])

    def test_keyed_accepts_correct_row(self):
        r = audit("A 的覆盖率为 0.910，SE 为 0.0090。",
                  [str(self.dir / "coverage.csv")], keyed=True)
        self.assertEqual(r["status"], "clean")
        self.assertEqual(r["keyed_lines"], 1)

    def test_integer_percent_is_checkable(self):
        (self.dir / "p.csv").write_text("value\n0.95\n", encoding="utf-8")
        r = audit("名义水平为 95%。", [str(self.dir / "p.csv")])
        self.assertEqual(r["status"], "clean")
        self.assertEqual(r["checked"], 1)

    def test_scientific_notation_does_not_match_zero(self):
        (self.dir / "z.csv").write_text("value\n0.0\n", encoding="utf-8")
        r = audit("偏差为 1e-13。", [str(self.dir / "z.csv")])
        self.assertEqual(r["status"], "needs_attention")
        self.assertEqual(r["unmatched"][0]["token"], "1e-13")

    def test_no_checkable_numbers_is_separate_status(self):
        r = audit("样本量 20，重复 1000 次。", [str(self.dir / "coverage.csv")])
        self.assertEqual(r["status"], "no_checkable_numbers")
        self.assertTrue(r["warnings"])


@needs_numpy
class HeatTemplateTests(unittest.TestCase):
    def test_heat_orders_and_cfl(self):
        script = ROOT / "assets" / "templates" / "heat_equation_study.py"
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([*PY, str(script), "--out", td],
                           check=True, capture_output=True, text=True)
            rows = read_csv(Path(td) / "heat_runs.csv")
        space = [r for r in rows if r["study"] == "space" and r["order"]]
        time = [r for r in rows if r["study"] == "time" and r["order"]]
        for r in space:
            self.assertAlmostEqual(float(r["order"]), 2.0, delta=0.25)
        for r in time:
            self.assertAlmostEqual(float(r["order"]), 1.0, delta=0.15)
        cfl = [r for r in rows if r["study"] == "cfl"]
        self.assertTrue(any(r["status"] == "unstable" for r in cfl))
        self.assertGreater(max(float(r["max_abs"]) for r in cfl), 1e3)


@needs_numpy
class HeteroRegressionTests(unittest.TestCase):
    def test_template_runs_and_reports_hc3(self):
        script = ROOT / "assets" / "templates" / "heteroskedastic_regression.py"
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([*PY, str(script), "--quick", "--out", td],
                           check=True, capture_output=True, text=True)
            est = read_csv(Path(td) / "hetero_estimates.csv")
            sim = read_csv(Path(td) / "hetero_simulation.csv")
            diag = json.loads((Path(td) / "hetero_diagnostics.json").read_text(encoding="utf-8"))
            meta = json.loads((Path(td) / "hetero_meta.json").read_text(encoding="utf-8"))
            table = (Path(td) / "hetero_table.tex").read_text(encoding="utf-8")
        self.assertEqual(len(est), 2)
        self.assertIn("se_hc3", est[0])
        self.assertGreater(meta["hc3_mean_se_ratio"], 1.02)
        self.assertGreater(diag["bp_p"], 0.0)
        self.assertLess(diag["n_used"], diag["n_planned"])
        self.assertEqual(len(sim), 2)
        self.assertIn("\\toprule", table)
        cov = {r["method"]: float(r["coverage"]) for r in sim}
        self.assertGreaterEqual(cov["ols_hc3"], cov["ols_conventional"] - 0.02)


@needs_numpy
class LeakageTemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(ROOT / "assets" / "templates"))
        import leakage_safe_classification as lsc
        cls.lsc = lsc
        cls.X, cls.y, cls.groups, cls.times = lsc.simulate_dataset(seed=5)

    @classmethod
    def tearDownClass(cls):
        sys.path.pop(0)

    def test_group_folds_keep_subjects_apart(self):
        folds = self.lsc.group_folds(self.groups, 3, 0)
        self.assertTrue(self.lsc.check_group_disjoint(self.groups, folds))

    def test_time_folds_never_put_future_in_train(self):
        folds = self.lsc.time_folds(self.times, 3)
        self.assertTrue(self.lsc.check_time_ordered(self.times, folds))

    def test_stratified_folds_have_both_classes(self):
        import numpy as np
        for _, test in self.lsc.stratified_folds(self.y, 3, 0):
            self.assertEqual(set(np.unique(self.y[test])), {0, 1})

    def test_pipeline_statistics_come_from_train_only(self):
        import numpy as np
        train = slice(0, 160)
        pipe = self.lsc.SafePipeline().fit(self.X[train], self.y[train])
        expected = np.nanmedian(self.X[train], axis=0)
        np.testing.assert_allclose(pipe.medians_, expected)
        full = np.nanmedian(self.X, axis=0)
        self.assertFalse(np.allclose(pipe.medians_, full) and
                         not np.allclose(expected, full))
        Z = pipe.transform(self.X)
        self.assertTrue(np.all(np.isfinite(Z)))

    def test_cli_writes_leakage_checks(self):
        script = ROOT / "assets" / "templates" / "leakage_safe_classification.py"
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([*PY, str(script), "--out", td],
                           check=True, capture_output=True, text=True)
            meta = json.loads((Path(td) / "clf_meta.json").read_text(encoding="utf-8"))
            self.assertTrue(meta["leakage_checks"]["group_disjoint"])
            self.assertTrue(meta["leakage_checks"]["time_ordered"])
            rows = read_csv(Path(td) / "clf_folds.csv")
            self.assertTrue(all(int(r["group_overlap"]) == 0
                                for r in rows if r["strategy"] == "group"))


class MathExampleTests(unittest.TestCase):
    def test_quadratic_boundary_and_counterexample(self):
        from fractions import Fraction
        for j in range(21):
            x = Fraction(j, 10)
            self.assertGreaterEqual(x * x - 2 * x + 1, 0)
        self.assertEqual(1 - 2 + 1, 0)
        self.assertLess(1 - 2, 0)

    def test_congruence_examples(self):
        self.assertEqual([x for x in range(6) if (4 * x - 3) % 6 == 0], [])
        self.assertEqual([x for x in range(6) if (4 * x - 2) % 6 == 0], [2, 5])

    def test_congruence_finite_check(self):
        from math import gcd
        for m in range(2, 20):
            for a in range(-5, 6):
                for b in range(-5, 6):
                    d = gcd(a, m)
                    self.assertEqual(sum((a * x - b) % m == 0 for x in range(m)), d if b % d == 0 else 0)

    def test_root_example(self):
        lo, hi = 1.0, 2.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if mid * mid < 2:
                lo = mid
            else:
                hi = mid
        x = 1.0
        for _ in range(8):
            x = (x + 2 / x) / 2
        self.assertLess(abs(((lo + hi) / 2) ** 2 - 2), 1e-10)
        self.assertLess(abs(x * x - 2), 1e-10)
        with self.assertRaises(ZeroDivisionError):
            _ = (0 + 2 / 0) / 2


class EnglishDraftTests(unittest.TestCase):
    def test_english_figure_table_refs(self):
        draft = "# Abstract\nShort.\n\nFigure 3.1: Error versus mesh size.\n\nAs shown in Figure 3.1 and Table 2, the error decays.\n"
        r = lint(draft)
        self.assertEqual(r["undefined_en_fig_tabs"], ["Table 2"])
        self.assertEqual(r["unused_en_fig_tabs"], [])
        self.assertEqual(r["abstracts"]["en_words"] is not None, True)

    def test_english_advisories_in_english(self):
        draft = "We run an iterative algorithm with random initialization and report the results."
        r = lint(draft, major="information-computing")
        self.assertEqual(len(r["advisories"]), 2)
        self.assertTrue(all(not re.search(r"[\u4e00-\u9fff]", a) for a in r["advisories"]))

    def test_chinese_advisories_unchanged(self):
        r = lint("本文使用迭代算法并随机初始化。", major="information-computing")
        self.assertTrue(all(re.search(r"[\u4e00-\u9fff]", a) for a in r["advisories"]))

    def test_english_negated_causal_not_flagged(self):
        r = lint("This correlation does not cause anything; it cannot be causal.", major="statistics")
        self.assertEqual(r["advisories"], [])

    def test_audit_skips_english_structural_numbers(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "r.csv"
            f.write_text("method,err\nA,0.123\n", encoding="utf-8")
            r = audit("See Section 2.4 and Figure 3.1; the error is 0.123.", [str(f)])
            self.assertEqual(r["status"], "clean")
            self.assertEqual(r["checked"], 1)


class PackagingTests(unittest.TestCase):
    def test_frontmatter(self):
        s = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(s.startswith("---\nname: undergrad-math-thesis-guide\ndescription: "))
        self.assertEqual(s.split("---", 2)[1].count("description:"), 1)

    def test_links(self):
        for p in ROOT.rglob("*.md"):
            for ref in re.findall(r"`((?:references|scripts|examples|tests|assets)/[\w./-]+\.(?:md|py|json))`", p.read_text(encoding="utf-8")):
                with self.subTest(file=p.name, ref=ref):
                    self.assertTrue((ROOT / ref).is_file())

    def test_all_references_indexed(self):
        s = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for p in (ROOT / "references").rglob("*.md"):
            with self.subTest(p=p.name):
                self.assertIn(p.relative_to(ROOT).as_posix(), s)

    def test_weights(self):
        self.assertEqual((sum(DIFFICULTY.values()), sum(REVIEW.values())), (100, 100))

    def test_case_coverage(self):
        cases = json.loads((ROOT / "tests/evaluation-cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        self.assertTrue(
            {"topic", "literature", "proposal", "outline", "writing", "proof", "experiment", "review", "revision", "defense", "out-of-scope"}
            <= {c["mode"] for c in cases}
        )
        self.assertTrue({"math-education", "pure-mathematics", "information-computing", "statistics"} <= {c["major"] for c in cases})
        self.assertTrue(all(c["must"] and c["must_not"] for c in cases))

    def test_cli(self):
        cmd = [sys.executable, str(ROOT / "scripts/quality_gate.py"), "difficulty", json.dumps({"scores": uniform(2), "feasibility": "feasible"})]
        r = subprocess.run(cmd, capture_output=True, text=True, check=True)
        self.assertTrue(json.loads(r.stdout)["default_recommended"])

    def test_cli_bad_input(self):
        cmd = [sys.executable, str(ROOT / "scripts/quality_gate.py"), "review", '{"scores":{"math":99}}']
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

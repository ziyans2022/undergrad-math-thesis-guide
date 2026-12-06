# Undergraduate Mathematics Thesis Guide · v2.7

[English](README.md) | **简体中文**

保留原 Skill 名称 `undergrad-math-thesis-guide`，**中英文兼容：按用户输入的语言决定回复与论文输出语言**（中文输入出中文，英文输入出英文）。覆盖**数学师范、信息与计算科学、统计学、基础数学与应用数学**，并新增不限专业的基础数学证明构造与内容生成工作流（例子、反例、推广、多证法）。核心入口 `SKILL.md`，按任务-核心依赖矩阵按需加载 `references/`（每轮仅需读取 2–3 个文件）。

## 目录结构
- `SKILL.md`：核心入口、防代写脚手架、路由与跨专业联动、按需加载矩阵、标准项目交接卡。
- `references/core/`：`quality-and-methods.md`（数学验证 + 证据协议 + 研究方法）、`difficulty-calibration.md`（五维难度与硬阻塞）、`language-and-english-writing.md`（语言协议与英文论文规范）。
- `references/majors/`：四专业指南，**均内置专属核心模板、均衡难度题库与常见翻车点**（师范含课标/教材对比与教学设计表；信计含 ML 数学底色规则、伪代码、EOC 公式与代码附录；统计含分模型诊断速查表与 SPSS/R/Python 转三线表规范）。
- `references/workflows/`：10 个全流程工作流（新增 `proof-and-generation.md`：基础数学证明与例子/反例/推广生成）（含三方向分体式章节骨架、分专业审稿映射与红线清单、数据字典/Table 1/三线表模板、代码生成与复现规范）。
- `assets/templates/`：五个可直接改用的可运行骨架——`convergence_study.py`（停止准则/达标条件分列、真误差与上界、EOC 连续性）、`mc_simulation.py`（覆盖率/有效数/配对差/BCa 状态/随机流分离）、`heat_equation_study.py`（空间阶/时间阶/CFL）、`heteroskedastic_regression.py`（OLS/HC3/诊断/三线表）、`leakage_safe_classification.py`（分层/分组/时间切分与折内流水线）。
- `scripts/quality_gate.py`：纯 Python 3 标准库确定性工具（`difficulty`、`review`、`lint`、`audit`）。
- `examples/worked-cases.md`：四专业端到端微型示范（含典型纠偏与答辩 L4 追问）。
- `tests/`：开发期单元测试与 41 条行为评估用例（部署到纯运行时 Skill 平台时，可仅打包 `SKILL.md`、`references/`、`examples/`、`scripts/`、`assets/`）。

## 可选辅助工具（Python 3）
`scripts/quality_gate.py` 只用标准库；`assets/templates/` 下的五个模板脚本需要 NumPy（`mc_simulation.py` 可选 SciPy）：

```sh
pip install -r requirements.txt
```

未安装 NumPy 时，单元测试会自动跳过模板相关用例，其余照常运行。

在 Skill 根目录运行：

```sh
# 1. 五维难度复算
python scripts/quality_gate.py difficulty '{"scores":{"knowledge":2,"materials":2,"methods":2,"workload":3,"independence":2},"feasibility":"feasible"}'

# 2. 审稿门槛、告警与可选专业重点复算
python scripts/quality_gate.py review '{"scores":{"math":16,"depth":14},"scope":"partial","major":"statistics"}'

# 3. Markdown / LaTeX 论文草稿静态体检（占位符、标题层级、label/ref、cite/bib、中文图/表与英文 Figure/Table 编号引用、摘要字数与按草稿语言输出的专业启发式提醒）
python scripts/quality_gate.py lint path/to/draft.md --major math-education
python scripts/quality_gate.py lint path/to/draft.tex --bib path/to/refs.bib --major information-computing

# 4. 运行自动化单元测试
python -m unittest discover -s tests -v

# 5. 正文数字与脚本输出对账（小数、百分数与科学计数法；整数需显式开启）
python scripts/quality_gate.py audit path/to/draft.md --results results/
python scripts/quality_gate.py audit path/to/draft.tex --results results/exp1.csv results/model.json --include-integers

# 5b. 按文件/行键/列名对账：定位"把 A 的覆盖率抄成 B 的数"
python scripts/quality_gate.py audit path/to/draft.md --results results/coverage.csv --keyed --key-column method

# 6. 直接运行五个模板脚本（先用 --quick 自检，再放大 B）
python assets/templates/convergence_study.py --out results
python assets/templates/mc_simulation.py --quick --out results
python assets/templates/heat_equation_study.py --out results
python assets/templates/heteroskedastic_regression.py --quick --out results
python assets/templates/leakage_safe_classification.py --out results
```

Windows 下若引号转义不便，可将 JSON 保存至文件后用 `@input.json` 传入（如 `python scripts/quality_gate.py review @input.json`）。工具只做确定性复算与静态文本体检，不替代数学证明判断或证据真伪核验。

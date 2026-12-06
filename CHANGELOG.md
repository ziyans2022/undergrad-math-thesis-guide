# CHANGELOG

## v2.8
- **Skill content translated to English**: `SKILL.md`, every file in `references/core/`, `references/majors/`, `references/workflows/`, and `examples/worked-cases.md` are now written in English, with all structure, tables, numbering, paths, code, LaTeX, script flags and status labels preserved. Chinese terms that students and schools use (e.g. opening report (开题报告), three-line table (三线表), teaching practicum (教育实习)) are kept in parentheses on first use; Chinese caption, abstract and placeholder strings that illustrate Chinese thesis conventions or that `scripts/quality_gate.py` parses (`[未运行]`, `[待核验]`, `图3.1`, `## 摘要`, …) are kept literally.
- **Replies and thesis output still follow the user's input language**: an explicit language rule now sits at the top of `SKILL.md` (detect the language of the latest message; reply and write all thesis content in it unless asked otherwise; use standard Chinese mathematical terminology and Chinese thesis conventions when replying in Chinese). `references/core/language-and-english-writing.md` now covers Chinese-output conventions (structure, abstract length, numbering, captions and references, GB/T 7714, terminology, wording) alongside the English ones.
- **Chinese trigger terms kept in the description**: the `SKILL.md` description is English first, followed by a list of Chinese trigger phrases (本科数学毕业论文、数学师范论文、信计毕设、统计毕业论文、开题报告、文献综述、证明检查、答辩, …).
- README updated to say that skill content is English and replies follow the user's input language.

## v2.7
- **中英文兼容 / Bilingual**：按用户输入的语言决定回复与论文输出语言（中文输入出中文，英文输入出英文；用户明确指定时以指定为准）。新增 `references/core/language-and-english-writing.md`（语言协议、英文论文结构、定理环境、交叉引用、引文体例、数学英语写法、双语交付与术语表）。`SKILL.md` 描述改为中英双语，执行协议新增第 0 步“确定语言”。
- **基础数学证明与生成**：新增 `references/workflows/proof-and-generation.md`，覆盖证明构造（命题校准、按命题类型选路线、引理分解、反例并行搜索、输出格式、可选 SymPy/Sage/Lean 核对）与内容生成（例子、反例、特殊情形、推广、等价刻画、多证法、习题，及生成后质量门）。任何专业的证明任务都走此工作流，不限于数学师范；新增 `generation` 任务路由。`pure-mathematics.md` 题库从 14 题扩到 30 题（抽象代数、几何拓扑、实/复/泛函分析、组合图论、概率）。
- **`quality_gate.py` 英文支持**：`lint` 识别英文 `Figure/Table X` 题注与引用（新增 `undefined_en_fig_tabs` / `unused_en_fig_tabs`），专业提示的关键词增加英文同义词并按草稿语言输出中文或英文提示，英文否定语境不误报因果；`audit` 跳过 `Figure/Table/Section/Eq./Theorem` 等结构词后的编号。
- **测试**：87 → 92 条；评估用例 37 → 41 条（E38–E41：英文写作、中文证明、反例生成、统计方向英文推广）。
- **README**：README 改为纯英文版本；简介改为覆盖数学各方向。

## v2.6.1
- **测试可移植性**：模板测试改用 `python -E` 调用脚本（原 `-I` 会屏蔽用户级 site-packages，`pip install --user` 安装的 NumPy 不可见，导致 6 条用例报错）；未安装 NumPy 时模板相关用例自动跳过。
- **依赖说明**：新增 `requirements.txt`（NumPy，SciPy 可选），README 注明只有模板脚本需要 NumPy。

## v2.6
本版针对"代码结果如何写进论文结论"的判定错误，按三条验收回归测试组织：同精度比较必须报告是否达到同一误差目标；改 bootstrap 次数必须保留同一份数据；数值抄错行必须定位到具体行与列。

- **`convergence_study.py` 重写判定层（P0）**：把算法停止条件（`status` / `stop_reason`）与实验达标条件（`achieved_target` / `iterations_to_target` / `evals_to_target`）分开。CSV 分列记录近似解、残差、真误差、误差上界、停止原因与 f/f' 求值次数，并新增 `convergence_trace.csv` 逐步轨迹。实测 $(x-1)^3$、容差 $10^{-10}$ 时 Newton 与割线法仍报 `converged`，但真误差约 $4.5\times10^{-4}$，现在会明确标为未达标并给出诊断。修复：二分法端点改用符号比较（$10^{-200}(x^2+1)$ 不再因乘积下溢误判可二分）；割线法初值残差达标时按真误差记录而非写成 0；EOC 只使用末尾连续、有效、同一度量的迭代点（不再跨过被删除点）；收敛判定移到更新之后（最后一步落到根上不再返回 `max_iter`）；增加浮点停滞检测。
- **`mc_simulation.py` 重写随机流与汇总（P0）**：`t_quantile(0.999, 1)` 由错误的 100 修正为 318.309（解析特例 + 可选 SciPy + 自适应上界）；数据生成与 bootstrap 用 `SeedSequence.spawn(2)` 分成两个子流，改 `--boot` 数据指纹逐位不变（JSON 写入 `data_fingerprint` 供测试比对）；BCa 对退化比例、jackknife 零方差、调整概率越界与反序端点返回状态而非静默零宽；汇总新增计划/有效/失败数与覆盖率分母，新增 `mc_pairwise.csv` 报告配对覆盖率差及 MCSE；末尾不再写"超过 2×MCSE 才可称系统偏差"，改为报告偏离量与模拟精度。
- **`quality_gate.py audit` 升级（P0）**：改用 `Decimal` 按原文显示精度比对，百分比（含 `95%` 这类整数百分数）与科学计数法不再被跳过或宽松匹配，`1e-13` 不再等于 `0`；新增 `--keyed` / `--key-column` 按文件、行键、列名核验，抄错行时输出"该数值出现在 coverage.csv 第 3 行、行键 B 的 coverage 列，而本行键为 A"；"零项可核验"单独返回 `no_checkable_numbers` 状态。
- **新增三个实验模板（P1）**：`heat_equation_study.py`（空间阶对照解析解、时间阶对照半离散解、CFL 失稳与计算成本）、`heteroskedastic_regression.py`（数据字典、缺失与有效样本量、OLS/普通 SE/HC3、BP 与 Cook、自动 LaTeX 三线表、覆盖率模拟）、`leakage_safe_classification.py`（分层/分组/时间切分，折内填补-标准化-筛选-逻辑回归，验证集选阈值，AUC/Brier/F1 与校准表，泄漏自检写入元数据）。
- **接线**：`SKILL.md` 统计分支先判定"参数推断 vs 预测评估"，质量门槛新增"模拟"一条并强化"复现"；`code-generation.md` 增补停止/达标分离、EOC 连续性、随机流纪律与 keyed 对账；`information-computing.md` 增补差分格式三件事；`statistics.md` 增补分流与三个模板入口；`experiment.md` 的三线表模板补真误差/达标列与 HC3 列。
- **测试**：66 → 87 条。新增三条验收回归（达标判定、bootstrap 次数不变数据、错行错列定位）及其边界补测（符号判定、割线初值、Newton 末步、EOC 连续性、BCa 退化、整数百分数、科学计数法零值、零项可核验）；新增三个模板的可运行性与结论断言（热方程阶数、HC3 比率与区间、分组不跨折与时间不倒灌）；评估用例 33 → 37 条（E34–E37）。

## v2.5
- **`quality_gate.py` 新增 `audit` 子命令（代码与论文数字对账）**：从 `results/*.csv`、`*.json` 或整个目录读入脚本输出，扫描草稿中的小数与科学计数法，按**显示精度**做四舍五入比对（CSV 的 0.0334 与正文的 0.033 视为一致），输出未匹配数值的行号、上下文与统计。默认跳过整数（章节号、年份、页码），`--include-integers` 可开启；`%` 按比例换算后双向匹配；代码块与 `\cite`/`\ref`/`\label` 内容不参与扫描。修掉一个实现期发现的坑：`%` 曾按 LaTeX 注释整行截断，导致所有百分数丢失。
- **`_major_advisories` 改为同义词族正则**：原先的 `关键词 in 文本` 只能命中"显著提升"，现覆盖"明显提高/大幅改善/效果显著增强"等变体；新增否定语境识别（"不能说明因果"不再误报因果，仍能识别"导致 Y 上升"）；p 值检出现在兼容 `p 值` 写法，并把"可信区间"纳入 CI 判断；信息计算的停止准则族补入"停机准则/终止条件/收敛判据/迭代预算"。
- **题库补三类缺口**：信计新增"机器学习与智能优化的数学分析"5 题（逻辑回归 vs SVM 损失与间隔、梯度/动量/Adam 病态问题收敛、分裂准则与剪枝、GA/PSO 与梯度法成本对比、核岭回归泛化），并规定必须显式给出损失与更新规则、以经典方法为基线；统计新增"贝叶斯与层次模型"3 题、"因果推断（观察性数据）"3 题（PSM/IPW 平衡诊断、DID 平行趋势、弱工具 IV），均要求先写识别假设、无真实数据时声明为模拟研究。
- **测试**：54 → 66 条，新增 audit 7 条（舍入接受、百分数、行号定位、整数与年份跳过、目录与 JSON 输入、空结果、代码块忽略）与同义词族 5 条（正向命中、否定不误报、CI 抑制、停止准则同义词）；评估用例 32 → 33 条（E33 数字对账）。

## v2.4
- **选题工作流重写（`topic-selection.md` 1.7 KB → 9.7 KB）**：原文件只有一个候选卡模板，只有"输出什么"没有"怎么诊断"。新增四步收敛法（拆句→提问化→定形态→卡可行性）；结论形态五分类（验证/比较/改进/反例/设计）及其对章节结构与审稿权重的影响；**坏题识别器**（术语堆砌、无问题、对象过大、伪实证、纯系统、双主题六种形态，每种给判定问句与修法）与三问自检；**撞题扫雷**（三组检索式、top-10 记录、撞车/常见/空白三档判据、差异点必填、无检索权限的处理）；**分专业必填字段表**（17 个字段 × 四专业，缺项不得开题）与四专业最小补充卡。
- **信计新增"系统开发型课题折中路径"**：篇幅配比（系统 ≤25%）、三层验收（L1 载体不算成果 / L2 数学内核及格线 / L3 边界分析）、六章骨架、题目命名改写规则、红线与答辩追问；题库补"系统载体型"2 题。
- **统计新增"真实但弱的便利样本数据"章节**：判定标准、允许/禁止结论对照表、必须报告的六项、三条补救（事后分层加权/敏感性/重新定位）、措辞正反例、与伪造的界限；核心章结构补"抽样方式"，题库补弱数据 2 题。
- **接线**：`SKILL.md` 质量门槛新增"选题"一条；`literature-survey.md` 增加选题扫雷与开题检索的衔接；评估用例 26 → 32 条（E27–E32 覆盖系统型、弱数据、术语堆砌、必填字段、无权限查重、题域过大）。

## v2.3
- **新增 `code` 主任务与 `references/workflows/code-generation.md`**：此前"写代码/改代码/复现表图"只能被塞进 `experiment`，而该文件只讲实验设计、无任何代码规范。新工作流覆盖语言与依赖选择、交付目录结构、可复现四件套与运行记录块、函数契约（`converged/max_iter/singular/stagnated/diverged`）、信计数值红线（禁 `inv`、灾难性抵消、停止准则语义、EOC 舍入污染、发散检测、计时协议）、统计红线（切分/泄漏、VIF 与 Cook 阈值、缺失机制、模拟研究 MCSE）、图表规范（中文字体 rcParams、矢量图、色盲友好配色）、代码审阅清单与"正文数字 ↔ `results/` 对账"。
- **新增 `assets/templates/`**：`convergence_study.py`（二分/Newton/割线公平对比，EOC 可信性判定，`singular`/`diverged` 失败用例，落盘 CSV+JSON）与 `mc_simulation.py`（对数正态 DGP、t/percentile/BCa 三法区间覆盖率、MCSE、`SeedSequence.spawn` 种子派生、内置 t 分位数数值实现）。
- **修复 `lint` 在 LaTeX 稿上的中文图表误报**：此前 `.tex` 正文中任何"图 3-1""表 3-2"都会被判为 `undefined_zh_fig_tabs`（实测 100% 误报）。现新增 `latex_mode` 判定：能由 `\caption`/`\label{fig:...}` 解析的编号视为已解析，解析不出的降级为非阻塞 `numbering_hints` 并建议改用 `\ref`。Markdown 稿行为保持不变。
- **测试**：48 → 54 条，新增 LaTeX 编号解析 3 条、模板可运行性与可复现性（同种子两次输出逐字节一致）2 条、t 分位数对照 1 条；`test_links` 扩展到 `assets/`。

## v2.2
- **三方向分体式适配（师范 + 信计 + 统计）**：
  - `proposal-outline.md` 新增师范、信计、统计三套开箱即用的标准章节骨架；
  - `review-rubric.md` 新增三方向核心维度评分映射与专项高危红线清单，避免“一刀切”误判；
  - `math-education.md` 新增课标对齐与教材版本比较四维度、标准教学设计表与“设计意图”正反写法示范、真实实习数据联动统计学指引；
  - `information-computing.md` 新增机器学习/智能优化选题“拉回数学底色”规则、标准算法伪代码骨架、经验收敛阶（EOC）计算公式与代码仓库附录规范；
  - `statistics.md` 与 `experiment.md` 新增数据字典/描述性统计 Table 1 模板、分模型必查诊断速查表（回归/分类/时间序列/蒙特卡洛 MCSE）以及 SPSS/R/Python 原始输出转学术三线表规范。
- **升级 `scripts/quality_gate.py`**：
  - `review()` 新增可选 `major` 参数，输出该方向专项审稿核查清单；
  - `lint()` 新增中文正文“图/表编号引用一致性”检查（覆盖 Word/Markdown 高频痛点），并新增可选 `--major` 参数输出分专业非阻塞启发式风险提醒。
- **扩充示例与行为测试**：`examples/worked-cases.md` 升级为端到端微型示范（含纠偏与答辩 L4 追问）；`tests/evaluation-cases.json` 扩展至 26 条，补齐三方向典型翻车场景；全部单元测试通过。

## v2.1
- 目录重构与加载减负（`references/` 精简至 14 个文件），补齐工作流模板、单篇精读复现、排版与合规降重、三专业题库，新增 `quality_gate.py lint` 静态体检。

## v2.0
- 改为任务路由架构，补充四专业分支、五维难度与硬阻塞、审稿量表、证据与验证协议及纯 Python 辅助脚本。

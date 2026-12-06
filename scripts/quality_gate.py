"""Optional deterministic helpers for undergrad-math-thesis-guide v2.5.

Modes:
- difficulty: Recompute 5-dimension heuristic difficulty score and level.
- review: Recompute 8-dimension rubric score, hard blockers, pending status, warnings, and optional major focus.
- lint: Static structural & consistency check for Markdown/LaTeX thesis drafts (including Chinese fig/table refs and optional --major advisories).
- audit: Reconcile numbers written in the draft against numbers produced by scripts (results/*.csv, *.json).

No LLM calls or automatic mathematical/evidence truth inference; pure Python 3 stdlib.
"""
import argparse
import csv
import json
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

DIFFICULTY = dict(knowledge=25, materials=20, methods=20, workload=20, independence=15)
REVIEW = dict(topic=10, literature=10, math=20, methods=15, depth=20, evidence=10, structure=5, format=10)
BLOCKERS = {"critical_math_error", "fabrication", "unsupported_central_claim"}
MAJORS = ("math-education", "information-computing", "statistics", "pure-mathematics")

MAJOR_REVIEW_FOCUS = {
    "math-education": [
        "核查数学本体分析与例题解答无硬伤",
        "核查课标/教材表述是否核对原文，无编造页码或引语",
        "核查教学设计每个关键环节均有具体“设计意图”（非空话）",
        "核查未将构造错例或预期表现写成真实课堂实测",
    ],
    "information-computing": [
        "核查算法原理/收敛或梯度推导（避免纯调包）",
        "核查公平对比协议（同算例、停止准则、预算、函数求值次数、种子）",
        "核查经验收敛阶（EOC）或误差分析及至少一处失败/发散用例",
        "核查未运行代码未虚构耗时或迭代结果",
    ],
    "statistics": [
        "核查数据字典、许可来源与缺失清洗可复现",
        "核查无训练/测试数据泄漏（时间序列须按时间切分）",
        "核查模型假设诊断（残差/VIF/校准度/白噪声或蒙特卡洛 MCSE）",
        "核查报告效应量与置信区间，且未将相关性直接写成因果",
    ],
    "pure-mathematics": [
        "核查定义域、量词与全部假设完整无遗漏",
        "核查证明逐步推导无跳步、无有限验证替代证明",
        "核查至少一处假设必要性反例或方法边界分析",
        "核查已知定理出处清晰，未冒充原创",
    ],
}

PLACEHOLDER_RE = re.compile(r"\[待核验\]|\[待补[^\]]*\]|\[待核对[^\]]*\]|\[未运行\]|\b(?:TBD|TODO|FIXME|XXX)\b")
MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
TEX_HEADING_RE = re.compile(r"\\(chapter|section|subsection|subsubsection)\*?\{([^}]*)\}")
TEX_LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
TEX_REF_RE = re.compile(r"\\(?:eq|auto|page|c)?ref\{([^}]+)\}")
TEX_CITE_RE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}")
BIB_KEY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
EN_WORD_RE = re.compile(r"\b[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*\b")

ZH_CAPTION_RE = re.compile(r"^(?:\*\*|__)?(图|表)\s*([0-9]+(?:[.-][0-9]+)*)(?:\*\*|__)?(?:[\s:：]+.+)?$")
TEX_MODE_RE = re.compile(r"\\documentclass|\\begin\{document\}|^\s*\\(?:chapter|section|subsection)\*?\{", re.MULTILINE)
TEX_CAPTION_RE = re.compile(r"\\caption(?:of)?(?:\[[^\]]*\])?\s*\{")
TEX_FIGTAB_LABEL_RE = re.compile(r"\\label\{((?:fig|figure|tab|table)[^}]*)\}", re.IGNORECASE)
ZH_NUM_IN_TEXT_RE = re.compile(r"(图|表)\s*([0-9]+(?:[.-][0-9]+)*)")
# English drafts: "Figure 3.1: ..." captions and "see Figure 3.1" / "Table 2 shows" references
EN_CAPTION_RE = re.compile(r"^(?:\*\*|__)?(Figure|Fig\.|Table)\s*([0-9]+(?:[.-][0-9]+)*)(?:\*\*|__)?\s*[:.](?:\s+.+)?$")
EN_REF_RE = re.compile(r"\b(Figure|Fig\.|Table)s?\s*([0-9]+(?:[.-][0-9]+)*)")

# --- 同义词族：避免"显著提升"能命中而"明显提高""大幅改善"漏检 ---
FX_IMPROVE_RE = re.compile(r"(?:显著|明显|大幅|极大|较大|有效)(?:地)?(?:提升|提高|改善|增强|增长|上升)|成绩(?:提升|提高|上升)|\b(?:significantly|substantially|greatly|markedly)\s+(?:improv|increas|enhanc|rais)", re.IGNORECASE)
FX_EMPIRICAL_RE = re.compile(r"实验班|对照班|问卷调查|问卷|课堂实测|课堂观察|前测|后测|访谈|\b(?:experimental class|control class|control group|questionnaire|survey|pre-?test|post-?test|classroom observation|interview)s?\b", re.IGNORECASE)
FX_DESIGN_RE = re.compile(r"教学设计|\b(?:lesson|instructional|teaching) (?:design|plan)", re.IGNORECASE)
FX_INTENT_RE = re.compile(r"设计意图|\bdesign (?:intent|rationale)|\bpurpose of (?:this|the) (?:step|activity)", re.IGNORECASE)
ALGO_RE = re.compile(r"算法|迭代|数值实验|仿真|\b(?:algorithm|iteration|iterative|numerical experiment|simulation)s?\b", re.IGNORECASE)
STOP_CRITERION_RE = re.compile(r"停止准则|停机准则|终止条件|容差|收敛判据|最大迭代|迭代预算|\btol\b|stopping (?:criterion|criteria|rule)|termination (?:criterion|condition)|tolerance|max(?:imum)? (?:number of )?iterations?", re.IGNORECASE)
RANDOM_RE = re.compile(r"随机|蒙特卡洛|Monte\s*Carlo|初始化|抽样|训练集|\b(?:random|randomly|sampling|initiali[sz]ation|training set)\b", re.IGNORECASE)
SEED_RE = re.compile(r"种子|\bseeds?\b|随机数状态|可完全复现|确定性|\bdeterministic\b|random state", re.IGNORECASE)
CAUSAL_RE = re.compile(r"因果|导致|归因于|引起|造成|决定了|\b(?:causes?|caused|causal|leads? to|results? in|attributed to)\b", re.IGNORECASE)
NEGATION_BEFORE_RE = re.compile(r"(?:(?:不|非|无|未|难以|无法|不能|不足以)[^。；！？]{0,6}|\b(?:not|no|cannot|can't|does not|do not|is not|neither|nor)\b(?:\s+\w+){0,2}\s*)$", re.IGNORECASE)
PVAL_RE = re.compile(r"[pP]\s*[<≤=]\s*0?\.\d+|[pP]\s*值")
CI_SE_RE = re.compile(r"置信区间|可信区间|标准误|\bCI\b|\bSE\b|confidence interval|credible interval|standard error", re.IGNORECASE)
AUTH_RE = re.compile(r"授权|审批|知情同意|伦理|样本量|\bn\s*=|informed consent|ethic|approval|sample size", re.IGNORECASE)
CLAIM_RE = re.compile(r"定理|命题|\b(?:Theorem|Proposition)\b")
EDGE_RE = re.compile(r"反例|边界|假设|适用条件|counterexample|boundary|assum|hypothes", re.IGNORECASE)
ZH_REF_PREFIX_RE = re.compile(r"(?:如|见|由|在|从|据|按|参考|详见|对比)\s*(图|表)\s*([0-9]+(?:[.-][0-9]+)*)")
ZH_REF_SUFFIX_RE = re.compile(r"(图|表)\s*([0-9]+(?:[.-][0-9]+)*)\s*(?:所示|可见|显示|表明|给出|列出|中)")
CAPTION_SENTENCE_HINTS = ("所示", "可见", "显示", "表明", "给出", "列出")


def _integer(value, low, high, key):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{key}: expected integer in [{low}, {high}]")
    return value


def _validate_major(major):
    if major is not None and major not in MAJORS:
        raise ValueError(f"invalid major: expected one of {MAJORS} or None")
    return major


def difficulty(scores, feasibility="unknown"):
    if not isinstance(scores, dict) or set(scores) != set(DIFFICULTY):
        raise ValueError("difficulty requires exactly five named scores")
    if feasibility not in ("feasible", "blocked", "unknown"):
        raise ValueError("invalid feasibility")
    total = sum(DIFFICULTY[k] * _integer(scores[k], 1, 5, k) for k in DIFFICULTY)
    level = "L1" if total < 180 else "L2" if total < 300 else "L3" if total < 400 else "L4"
    score_str = str((Decimal(total) / Decimal(100)).quantize(Decimal("0.01")))
    high_risk_dims = [k for k in DIFFICULTY if scores[k] >= 4]
    return {
        "score": score_str,
        "level": level,
        "feasibility": feasibility,
        "default_recommended": level == "L2" and feasibility == "feasible",
        "high_risk_dimensions": high_risk_dims,
    }


def review(scores, scope="partial", blockers=(), pending=False, major=None):
    if not isinstance(scores, dict) or not set(scores) <= set(REVIEW):
        raise ValueError("invalid review score keys")
    if scope not in ("full", "partial") or type(pending) is not bool:
        raise ValueError("invalid scope/pending")
    if not isinstance(blockers, (list, tuple, set)) or not set(blockers) <= BLOCKERS:
        raise ValueError("invalid blockers")
    _validate_major(major)
    assessed = {k: _integer(v, 0, REVIEW[k], k) for k, v in scores.items() if v is not None}
    total = sum(assessed.values())
    denominator = sum(REVIEW[k] for k in assessed)
    unassessed = [k for k in REVIEW if k not in assessed]
    full = scope == "full" and not unassessed
    warnings = []
    if scope == "full" and unassessed:
        warnings.append("scope='full' downgraded to 'partial' due to unassessed dimensions")
    blocker_list = sorted(set(blockers))
    grade = None
    if blocker_list:
        status = "blocked"
        if pending:
            warnings.append("pending=True is also active alongside hard blockers")
    elif pending:
        status = "pending"
    elif not full:
        status = "partial"
    else:
        status = "graded"
        grade = (
            "excellent" if total >= 90
            else "good" if total >= 80
            else "average" if total >= 70
            else "pass" if total >= 60
            else "fail"
        )
    result = {
        "score": total if denominator else None,
        "denominator": denominator,
        "status": status,
        "grade": grade,
        "blockers": blocker_list,
        "pending": pending,
        "unassessed": unassessed,
        "warnings": warnings,
    }
    if major is not None:
        result["major"] = major
        result["major_focus"] = MAJOR_REVIEW_FOCUS[major]
    return result


def _strip_tex_comment(line):
    return re.sub(r"(?<!\\)%.*$", "", line)


def _extract_abstracts(text):
    result = {"zh_chars": None, "en_words": None}
    md_sections = re.split(r"(?m)^(#{1,6}\s+.+)$", text)
    for idx in range(1, len(md_sections), 2):
        header = md_sections[idx].strip()
        body = md_sections[idx + 1] if idx + 1 < len(md_sections) else ""
        if re.search(r"^#{1,6}\s*摘\s*要\b", header):
            result["zh_chars"] = len(CJK_RE.findall(body))
        elif re.search(r"^#{1,6}\s*Abstract\b", header, re.IGNORECASE):
            result["en_words"] = len(EN_WORD_RE.findall(body))
    for match in re.finditer(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL):
        body = match.group(1)
        cjk_count = len(CJK_RE.findall(body))
        if cjk_count >= 10 and result["zh_chars"] is None:
            result["zh_chars"] = cjk_count
        elif cjk_count < 10 and result["en_words"] is None:
            result["en_words"] = len(EN_WORD_RE.findall(body))
    return result


def _brace_argument(text, start):
    """返回 text[start] 为 '{' 时与之配对的括号内容（支持一层嵌套）。"""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i]
    return ""


def _latex_caption_tokens(text):
    """从 \\caption{...} 与 \\label{fig:3-1} 中抽取"图3-1 / 表3-2"形式的编号。"""
    tokens = set()
    for m in TEX_CAPTION_RE.finditer(text):
        body = _brace_argument(text, m.end() - 1)
        for t in ZH_NUM_IN_TEXT_RE.finditer(body):
            tokens.add(f"{t.group(1)}{t.group(2)}")
    for m in TEX_FIGTAB_LABEL_RE.finditer(text):
        key = m.group(1)
        num = re.search(r"[0-9]+(?:[.-][0-9]+)*", key)
        if num:
            prefix = "图" if key.lower().startswith(("fig", "figure")) else "表"
            tokens.add(f"{prefix}{num.group(0)}")
    return tokens


def _en_token(kind, num):
    """Normalize "Fig." / "Figure" to one token, e.g. "Figure 3.1"."""
    kind = "Table" if kind.lower().startswith("tab") else "Figure"
    return f"{kind} {num}"


def _latex_en_caption_tokens(text):
    """English counterpart of _latex_caption_tokens: "Figure 3-1" / "Table 2" from captions and labels."""
    tokens = set()
    for m in TEX_CAPTION_RE.finditer(text):
        body = _brace_argument(text, m.end() - 1)
        for t in EN_REF_RE.finditer(body):
            tokens.add(_en_token(t.group(1), t.group(2)))
    for m in TEX_FIGTAB_LABEL_RE.finditer(text):
        key = m.group(1)
        num = re.search(r"[0-9]+(?:[.-][0-9]+)*", key)
        if num:
            kind = "Figure" if key.lower().startswith(("fig", "figure")) else "Table"
            tokens.add(f"{kind} {num.group(0)}")
    return tokens


def _has_causal_claim(text):
    """判定是否出现未被否定的因果表述（"不能说明因果"不算）。"""
    for m in CAUSAL_RE.finditer(text):
        prefix = text[max(0, m.start() - 24):m.start()]
        if NEGATION_BEFORE_RE.search(prefix):
            continue
        return True
    return False


def _is_english_draft(text):
    """A draft counts as English when English words clearly outnumber CJK characters."""
    return len(EN_WORD_RE.findall(text)) > 2 * len(CJK_RE.findall(text))


def _msg(english, zh, en):
    return en if english else zh


def _major_advisories(text, major):
    if major is None:
        return []
    english = _is_english_draft(text)
    advisories = []
    if major == "math-education":
        if FX_DESIGN_RE.search(text) and not FX_INTENT_RE.search(text):
            advisories.append(_msg(english, "检测到教学设计内容，但未出现“设计意图”说明，请核查每个关键环节是否写明设计意图。", "Lesson-design content detected but no design intent is stated; check that every key step explains its purpose."))
        if (FX_EMPIRICAL_RE.search(text) or FX_IMPROVE_RE.search(text)) and not AUTH_RE.search(text):
            advisories.append(_msg(english, "检测到实证/课堂效果表述，请核对是否具备真实授权数据及样本量说明，严禁虚构课堂实施。", "Empirical or classroom-effect claims detected; check for real, authorized data and a stated sample size. Never invent classroom implementation."))
    elif major == "information-computing":
        if ALGO_RE.search(text) and not STOP_CRITERION_RE.search(text):
            advisories.append(_msg(english, "检测到算法/实验内容，但未明确提及停止准则或容差，请核查公平实验协议。", "Algorithm/experiment content detected but no stopping criterion or tolerance is stated; check the fair-comparison protocol."))
        if RANDOM_RE.search(text) and not SEED_RE.search(text):
            advisories.append(_msg(english, "检测到随机过程相关表述，但未提及随机种子（seed），建议补充以确保可复现。", "Randomness detected but no random seed is mentioned; add one for reproducibility."))
    elif major == "statistics":
        if _has_causal_claim(text):
            advisories.append(_msg(english, "检测到“因果/导致”类强推断表述，请核查研究设计是否支持因果识别，避免把相关性写成因果。", "Causal language detected; check that the study design supports causal identification and does not present correlation as causation."))
        if PVAL_RE.search(text) and not CI_SE_RE.search(text):
            advisories.append(_msg(english, "检测到 p 值报告，但未出现置信区间或标准误，建议补充效应量与不确定性区间。", "p-values reported without confidence intervals or standard errors; add effect sizes and uncertainty intervals."))
    elif major == "pure-mathematics":
        if CLAIM_RE.search(text) and not EDGE_RE.search(text):
            advisories.append(_msg(english, "检测到定理/命题内容，建议核查是否完整写明假设条件及边界/反例讨论。", "Theorems/propositions detected; check that all hypotheses are stated and boundary cases or counterexamples are discussed."))
    return advisories


def lint(text, bib_text=None, major=None):
    """Static hygiene check for Markdown or LaTeX thesis drafts."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if bib_text is not None and not isinstance(bib_text, str):
        raise ValueError("bib_text must be a string or None")
    _validate_major(major)

    placeholders = []
    heading_jumps = []
    labels = set()
    refs = set()
    cited_keys = set()
    zh_captions = set()
    zh_refs = set()
    en_captions = set()
    en_refs = set()

    in_code_fence = False
    prev_md_level = None
    prev_tex_level = None
    tex_level_map = {"chapter": 1, "section": 2, "subsection": 3, "subsubsection": 4}

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_code_fence = not in_code_fence
            continue

        for m in PLACEHOLDER_RE.finditer(raw_line):
            placeholders.append({"line": lineno, "token": m.group(0)})

        if not in_code_fence:
            md_m = MD_HEADING_RE.match(raw_line)
            if md_m:
                level = len(md_m.group(1))
                if prev_md_level is not None and level > prev_md_level + 1:
                    heading_jumps.append({
                        "line": lineno,
                        "format": "markdown",
                        "from": prev_md_level,
                        "to": level,
                        "heading": md_m.group(2),
                    })
                prev_md_level = level

            # Chinese figure/table caption vs inline reference detection
            cap_m = ZH_CAPTION_RE.match(stripped)
            is_caption = (
                cap_m is not None
                and len(stripped) <= 60
                and not stripped.endswith(("。", "；", "？", "！"))
                and not any(h in stripped for h in CAPTION_SENTENCE_HINTS)
            )
            if is_caption:
                zh_captions.add(f"{cap_m.group(1)}{cap_m.group(2)}")
            else:
                for m in ZH_REF_PREFIX_RE.finditer(raw_line):
                    zh_refs.add(f"{m.group(1)}{m.group(2)}")
                for m in ZH_REF_SUFFIX_RE.finditer(raw_line):
                    zh_refs.add(f"{m.group(1)}{m.group(2)}")

            en_cap = EN_CAPTION_RE.match(stripped)
            if en_cap is not None and len(stripped) <= 120:
                en_captions.add(_en_token(en_cap.group(1), en_cap.group(2)))
            elif not stripped.startswith("\\caption"):
                for m in EN_REF_RE.finditer(raw_line):
                    en_refs.add(_en_token(m.group(1), m.group(2)))

        clean_tex = _strip_tex_comment(raw_line)
        tex_m = TEX_HEADING_RE.search(clean_tex)
        if tex_m:
            level = tex_level_map[tex_m.group(1)]
            if prev_tex_level is not None and level > prev_tex_level + 1:
                heading_jumps.append({
                    "line": lineno,
                    "format": "latex",
                    "from": prev_tex_level,
                    "to": level,
                    "heading": tex_m.group(2),
                })
            prev_tex_level = level

        for m in TEX_LABEL_RE.finditer(clean_tex):
            labels.add(m.group(1).strip())
        for m in TEX_REF_RE.finditer(clean_tex):
            for key in m.group(1).split(","):
                if key.strip():
                    refs.add(key.strip())
        for m in TEX_CITE_RE.finditer(clean_tex):
            for key in m.group(1).split(","):
                if key.strip():
                    cited_keys.add(key.strip())

    undefined_refs = sorted(refs - labels)
    unused_labels = sorted(labels - refs)
    unused_zh_fig_tabs = sorted(zh_captions - zh_refs)
    unused_en_fig_tabs = sorted(en_captions - en_refs)

    # LaTeX 稿的图表编号由编译器生成，正文里的"图 3-1"是手写编号，无法静态判定对错。
    # 能对上 \caption/\label 的视为已解析，对不上的降级为提示，不计入硬性问题。
    latex_mode = TEX_MODE_RE.search(text) is not None
    numbering_hints = []
    if latex_mode:
        resolved = zh_captions | _latex_caption_tokens(text)
        numbering_hints = [
            f"{token}：LaTeX 稿中的手写图表编号无法静态核对，建议改用 \\ref{{...}}"
            for token in sorted(zh_refs - resolved)
        ]
        en_resolved = en_captions | _latex_en_caption_tokens(text)
        numbering_hints += [
            f"{token}: hand-written figure/table number in a LaTeX draft cannot be checked statically; use \\ref{{...}} instead"
            for token in sorted(en_refs - en_resolved)
        ]
        undefined_zh_fig_tabs = []
        undefined_en_fig_tabs = []
    else:
        undefined_zh_fig_tabs = sorted(zh_refs - zh_captions)
        undefined_en_fig_tabs = sorted(en_refs - en_captions)

    missing_bib_keys = []
    unused_bib_keys = []
    if bib_text is not None:
        bib_keys = {m.group(1).strip() for m in BIB_KEY_RE.finditer(bib_text)}
        missing_bib_keys = sorted(cited_keys - bib_keys)
        unused_bib_keys = sorted(bib_keys - cited_keys)

    abstracts = _extract_abstracts(text)
    advisories = _major_advisories(text, major)
    issue_count = (
        len(placeholders)
        + len(heading_jumps)
        + len(undefined_refs)
        + len(missing_bib_keys)
        + len(undefined_zh_fig_tabs)
        + len(undefined_en_fig_tabs)
    )

    return {
        "status": "clean" if issue_count == 0 else "needs_attention",
        "issue_count": issue_count,
        "placeholders": placeholders,
        "heading_jumps": heading_jumps,
        "undefined_refs": undefined_refs,
        "unused_labels": unused_labels,
        "undefined_zh_fig_tabs": undefined_zh_fig_tabs,
        "unused_zh_fig_tabs": unused_zh_fig_tabs,
        "undefined_en_fig_tabs": undefined_en_fig_tabs,
        "unused_en_fig_tabs": unused_en_fig_tabs,
        "latex_mode": latex_mode,
        "numbering_hints": numbering_hints,
        "cited_keys_count": len(cited_keys),
        "missing_bib_keys": missing_bib_keys,
        "unused_bib_keys": unused_bib_keys,
        "abstracts": abstracts,
        "major": major,
        "advisories": advisories,
    }


# ---------------------------------------------------------------------------
# audit：正文数字与脚本输出对账
# ---------------------------------------------------------------------------

AUDIT_TOKEN_RE = re.compile(r"(?<![\w.])([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(%?)")
AUDIT_SKIP_PREFIX = ("第", "图", "表", "式", "章", "节", "页", "例")
# English structural words before a number ("Figure 3.1", "Section 2.4", "Eq. (3)") are not results
AUDIT_SKIP_WORD_RE = re.compile(r"\b(?:Figure|Fig\.|Table|Section|Sec\.|Chapter|Ch\.|Equation|Eq\.|Theorem|Lemma|Proposition|Corollary|Definition|Example|Remark|Appendix|Page|p\.|pp\.)\s*\(?$", re.IGNORECASE)
AUDIT_YEAR_RE = re.compile(r"^(?:19|20)\d{2}$")
RESULT_SUFFIXES = {".csv", ".json"}
AUDIT_STRIP_RE = [TEX_CITE_RE, TEX_REF_RE, TEX_LABEL_RE]
# 中线稿里的 "84.0%" 不是 LaTeX 注释；只有 % 前面不是数字时才按注释处理
AUDIT_COMMENT_RE = re.compile(r"(?<!\\)(?<![\d])%.*$")


def _to_decimal(raw):
    """把单元格原文转成 Decimal；百分比按比例换算，非有限值返回 None。"""
    if raw is None:
        return None
    s = str(raw).strip().replace(",", "").replace("，", "")
    if not s:
        return None
    pct = s.endswith("%")
    if pct:
        s = s[:-1].strip()
    try:
        value = Decimal(s)
    except (InvalidOperation, ValueError):
        return None
    if not value.is_finite():
        return None
    return value / Decimal(100) if pct else value


def _to_float(raw):
    value = _to_decimal(raw)
    return None if value is None else float(value)


def _walk_numbers(obj):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield float(obj)
    elif isinstance(obj, str):
        value = _to_float(obj)
        if value is not None:
            yield value
    elif isinstance(obj, dict):
        for item in obj.values():
            yield from _walk_numbers(item)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            yield from _walk_numbers(item)


def _flatten_json(obj, prefix=""):
    """把 JSON 展平成 (路径, Decimal)，用于定位到具体键。"""
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        value = Decimal(str(obj))
        if value.is_finite():
            yield prefix or "<root>", value, str(obj)
    elif isinstance(obj, str):
        value = _to_decimal(obj)
        if value is not None:
            yield prefix or "<root>", value, obj
    elif isinstance(obj, dict):
        for key, item in obj.items():
            child = f"{prefix}.{key}" if prefix else str(key)
            yield from _flatten_json(item, child)
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            yield from _flatten_json(item, f"{prefix}[{i}]")


def _iter_result_records(path, key_column=None):
    """逐条产出带来源定位的结果数值：file / row / key / column / value。"""
    p = Path(path)
    if p.is_dir():
        for f in sorted(p.rglob("*")):
            if f.suffix.lower() in RESULT_SUFFIXES:
                yield from _iter_result_records(f, key_column)
        return
    suffix = p.suffix.lower()
    if suffix == ".csv":
        with p.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            headers = reader.fieldnames or []
            if key_column is None:
                key_name = headers[0] if headers else None
            elif key_column in headers:
                key_name = key_column
            elif key_column.isdigit() and int(key_column) < len(headers):
                key_name = headers[int(key_column)]
            else:
                key_name = headers[0] if headers else None
            for lineno, row in enumerate(reader, start=2):
                key = row.get(key_name, "") if key_name else ""
                for col, raw in row.items():
                    if col is None:
                        continue
                    value = _to_decimal(raw)
                    if value is None:
                        continue
                    yield {
                        "file": str(p),
                        "row": lineno,
                        "key": (key or "").strip(),
                        "column": col,
                        "value": value,
                        "raw": raw,
                    }
    elif suffix == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        for path_str, value, raw in _flatten_json(data):
            parts = path_str.replace("[", ".").replace("]", "").split(".")
            yield {
                "file": str(p),
                "row": path_str,
                "key": parts[0] if parts else "",
                "column": parts[-1] if parts else path_str,
                "value": value,
                "raw": raw,
            }
    else:
        raise ValueError(f"unsupported results file: {p} (expected .csv or .json)")


def _iter_result_numbers(path):
    for rec in _iter_result_records(path):
        yield float(rec["value"])


def _token_decimal(token, pct):
    value = Decimal(token)
    return value / Decimal(100) if pct else value


def _token_quantum(token, pct):
    """按正文里实际写出的位数确定精度；科学计数法用其末位指数。"""
    exp = Decimal(token).as_tuple().exponent
    if pct:
        exp -= 2
    return Decimal(1).scaleb(exp)


def _token_matches(value, token, pct):
    """value 按 token 的显示精度四舍五入后是否等于 token。"""
    target = _token_decimal(token, pct)
    quantum = _token_quantum(token, pct)
    try:
        return value.quantize(quantum, rounding=ROUND_HALF_UP) == target
    except InvalidOperation:
        return False


def _iter_line_tokens(line):
    for m in AUDIT_TOKEN_RE.finditer(line):
        token, pct = m.group(1), m.group(2)
        is_float = "." in token or "e" in token.lower()
        if not is_float and not pct:
            yield token, pct, is_float, m.start()
            continue
        yield token, pct, is_float, m.start()


def _find_line_key(line, keys):
    """在正文行里找结果表行键（取最长匹配，避免 "A" 命中 "AB"）。"""
    best = None
    for key in keys:
        if not key:
            continue
        pattern = r"(?<![\w\-])" + re.escape(key) + r"(?![\w\-])"
        m = re.search(pattern, line)
        if m and (best is None or len(key) > len(best[0])):
            best = (key, m.start())
    return best[0] if best else None


def audit(draft_text, result_paths, include_integers=False, max_report=200,
          keyed=False, key_column=None):
    """把草稿中的数值与 results 文件中的数值按显示精度对账。

    默认只检查带小数、科学计数法或百分号的数值——整数多为章节号、年份、页码。

    keyed=True 时按"文件 / 行键 / 列名"核验：正文行里出现的结果表行键（如方法名 A/B）
    决定这一行应当从哪一行结果取值；若数值其实来自另一行或另一列，报告会直接指出
    它出现在哪个文件的第几行、哪一列——这正是"把 A 的覆盖率抄成 B 的数"的定位方式。

    比对使用 Decimal 按原文显示精度完成，因此 1e-13 不再与 0 相等，"95%" 不再被跳过。
    """
    if not isinstance(draft_text, str):
        raise ValueError("draft text must be a string")

    records = []
    files = []
    for path in result_paths:
        files.append(str(path))
        records.extend(_iter_result_records(path, key_column))

    if not records:
        return {
            "status": "no_results",
            "mode": "keyed" if keyed else "flat",
            "result_files": files,
            "result_value_count": 0,
            "checked": 0,
            "matched": 0,
            "unmatched": [],
            "warnings": ["results 中未找到任何数值，无法对账"],
        }

    values = [rec["value"] for rec in records]
    by_key = {}
    for rec in records:
        by_key.setdefault(rec["key"], []).append(rec)
    keys = sorted(by_key, key=len, reverse=True)

    checked = 0
    matched = 0
    keyed_lines = 0
    unmatched = []
    in_code_fence = False

    for lineno, raw_line in enumerate(draft_text.splitlines(), start=1):
        if raw_line.strip().startswith("```"):
            in_code_fence = not in_code_fence
            continue
        if in_code_fence:
            continue
        line = AUDIT_COMMENT_RE.sub("", raw_line)
        for pattern in AUDIT_STRIP_RE:
            line = pattern.sub(" ", line)

        line_key = _find_line_key(line, keys) if keyed else None
        expected = by_key.get(line_key) if line_key else None
        if expected:
            keyed_lines += 1

        for token, pct, is_float, start in _iter_line_tokens(line):
            if not is_float and not pct and not include_integers:
                continue
            if include_integers and not is_float and not pct and AUDIT_YEAR_RE.match(token):
                continue
            before = line[:start].rstrip()
            if before and before[-1] in AUDIT_SKIP_PREFIX:
                continue
            if before and AUDIT_SKIP_WORD_RE.search(before):
                continue

            checked += 1
            pool = expected if expected else records
            hit = any(_token_matches(rec["value"], token, pct) for rec in pool)
            if hit:
                matched += 1
                continue

            if len(unmatched) >= max_report:
                continue

            entry = {"line": lineno, "token": token + pct,
                     "context": line.strip()[:80]}
            if expected:
                entry["key"] = line_key
                entry["columns_expected"] = sorted({rec["column"] for rec in expected})
                elsewhere = []
                for rec in records:
                    if rec in expected:
                        continue
                    if _token_matches(rec["value"], token, pct):
                        elsewhere.append({
                            "file": rec["file"], "row": rec["row"], "key": rec["key"],
                            "column": rec["column"], "value": rec["raw"],
                        })
                entry["found_in"] = elsewhere[:5]
                if elsewhere:
                    src = elsewhere[0]
                    entry["diagnosis"] = (
                        f"该数值出现在 {Path(src['file']).name} 第 {src['row']} 行、"
                        f"行键 {src['key']} 的 {src['column']} 列，"
                        f"而本行键为 {line_key}——疑似错行或错列"
                    )
                else:
                    entry["diagnosis"] = (
                        f"行键 {line_key} 的数值列为 {entry['columns_expected']}，"
                        "该数值与任何一列都对不上"
                    )
            unmatched.append(entry)

    warnings = []
    if checked == 0:
        warnings.append("草稿中未发现可对账的数值（默认只查小数、科学计数法与百分数）")

    status = "clean" if not unmatched and checked else (
        "no_checkable_numbers" if checked == 0 else "needs_attention")
    return {
        "status": status,
        "mode": "keyed" if keyed else "flat",
        "result_files": files,
        "result_value_count": len(values),
        "checked": checked,
        "matched": matched,
        "keyed_lines": keyed_lines,
        "unmatched": unmatched,
        "warnings": warnings,
    }


def _load_json_arg(arg):
    if arg.startswith("@"):
        with open(arg[1:], encoding="utf-8") as f:
            return json.load(f)
    return json.loads(arg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="mode", required=True)

    p_diff = subparsers.add_parser("difficulty", help="Recompute 5-dimension difficulty score")
    p_diff.add_argument("input", help="JSON object of keyword arguments, or @path to a UTF-8 JSON file")

    p_rev = subparsers.add_parser("review", help="Recompute 8-dimension review score and hard blockers")
    p_rev.add_argument("input", help="JSON object of keyword arguments, or @path to a UTF-8 JSON file")

    p_lint = subparsers.add_parser("lint", help="Static check for Markdown/LaTeX thesis draft")
    p_lint.add_argument("draft", help="Path to a UTF-8 Markdown (.md) or LaTeX (.tex) draft file")
    p_lint.add_argument("--bib", default=None, help="Optional path to a UTF-8 BibTeX (.bib) file")
    p_lint.add_argument("--major", choices=MAJORS, default=None, help="Optional major for heuristic advisories")

    p_audit = subparsers.add_parser("audit", help="Reconcile draft numbers against results files")
    p_audit.add_argument("draft", help="Path to a UTF-8 Markdown (.md) or LaTeX (.tex) draft file")
    p_audit.add_argument("--results", nargs="+", required=True,
                         help="One or more .csv/.json files, or directories containing them")
    p_audit.add_argument("--include-integers", action="store_true",
                         help="Also check integers (years are skipped; noisier)")
    p_audit.add_argument("--keyed", action="store_true",
                         help="Reconcile by file/row-key/column: the results row key on a draft "
                              "line decides which row the numbers must come from")
    p_audit.add_argument("--key-column", default=None,
                         help="CSV column used as row key in --keyed mode (name or index; default first column)")

    args = parser.parse_args()
    try:
        if args.mode in ("difficulty", "review"):
            data = _load_json_arg(args.input)
            result = {"difficulty": difficulty, "review": review}[args.mode](**data)
        elif args.mode == "audit":
            draft_text = Path(args.draft).read_text(encoding="utf-8")
            result = audit(draft_text, args.results, include_integers=args.include_integers,
                           keyed=args.keyed, key_column=args.key_column)
        else:
            draft_text = Path(args.draft).read_text(encoding="utf-8")
            bib_text = Path(args.bib).read_text(encoding="utf-8") if args.bib else None
            result = lint(draft_text, bib_text=bib_text, major=args.major)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

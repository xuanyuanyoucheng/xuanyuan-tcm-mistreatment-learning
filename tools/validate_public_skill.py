#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_public_skill.py — 轩辕有承·中医误治警示学习助手 公共仓库离线验证器。

仅使用 Python 标准库，完全离线，不调用任何外部模型、翻译或内容 API。

用途：
  1. 维护者/CI 在每次提交、每个 Pull Request 上自动运行，校验公共仓库安全边界。
  2. 校验 RELEASE_MANIFEST.json / public-manifest.json 契约与磁盘内容一致。
  3. 阻止 contributor 通过 PR 删除安全边界文件、删除 SKILL.md 或减少 2709 个公共学习单元。

用法：
  python tools/validate_public_skill.py --repo <仓库根>
  python tools/validate_public_skill.py --repo <仓库根> --base-ref <基线commit>
"""

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

OWNER = "xuanyuanyoucheng"
CHECK_NAME = "validate-public-skill"

CARD_DIRS = ("warning-cases", "medical-discourses", "evidence-fragments", "collections")

REQUIRED_ROOT_FILES = (
    "README.md",
    "LICENSE",
    "LICENSE-CODE",
    "SKILL.md",
    "RELEASE_MANIFEST.json",
    "public-manifest.json",
    "CONTRIBUTING.md",
    "CONTRIBUTING.en.md",
    "GOVERNANCE.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CODEOWNERS",
    "CHANGELOG.md",
    "OWNER_REVIEW_GUIDE.md",
    "community/proposals/README.md",
    "community/proposals/TEMPLATE.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/card-correction.yml",
    ".github/ISSUE_TEMPLATE/skill-improvement.yml",
    ".github/ISSUE_TEMPLATE/security-report.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/workflows/validate-public-skill.yml",
    "tools/validate_public_skill.py",
)

SECURITY_BOUNDARY_FILES = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "LICENSE-CODE",
    "RELEASE_MANIFEST.json",
    "public-manifest.json",
    "CONTRIBUTING.md",
    "CONTRIBUTING.en.md",
    "GOVERNANCE.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CODEOWNERS",
    "CHANGELOG.md",
    "OWNER_REVIEW_GUIDE.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/workflows/validate-public-skill.yml",
    "tools/validate_public_skill.py",
)

REQUIRED_PROPOSAL_FIELDS = (
    "proposal_id",
    "target_public_id",
    "修改类型",
    "当前内容",
    "建议内容",
    "修改理由",
    "安全影响",
    "是否涉及功能变量",
    "not_a_rule确认",
    "是否涉及个人诊疗建议",
    "提交者GitHub账号",
    "许可证确认",
)

DISCLAIMER_FRAGMENT = "不构成诊断、处方、剂量或治疗建议"
NOT_A_RULE_FRAGMENT = "not_a_rule"

# 面向读者的个人诊断/处方/剂量指令启发式（已对现有 2709 卡 + 导航文件验证为 0 命中）
READER_PRESCRIPTION_PATTERNS = (
    re.compile(r"(?:你|您|汝)\s*(?:应该|应当|可以|需要|建议|务必|必须|切记|千万|最好|宜|不宜|不要|勿|别再|还是)\s*(?:服用|口服|用药|服药|吃|贴|敷|按方|照方|煎服|剂量|每次|每日|每天|疗程)"),
    re.compile(r"(?:按|照)\s*(?:此|这个|以上|上述|下列)\s*(?:处方|药方|方|剂量)\s*(?:服用|口服|吃|用药|服药)"),
    re.compile(r"(?:你|您)\s*(?:每次|每日|每天|一日|一次)\s*[0-9一二三四五六七八九十百]+\s*(?:次|剂|丸|片|粒|克|钱|两|毫升|匙)"),
    re.compile(r"(?:你|您)\s*(?:服用|口服|用药|服药|吃|贴|敷)\s*[0-9一二三四五六七八九十百]+\s*(?:次|剂|丸|片|粒|克|钱|两|毫升|匙)"),
    re.compile(r"(?:你|您)\s*(?:是|属于|患了)\s*(?:风寒|风热|气虚|血虚|阴虚|阳虚|湿热|寒湿|痰湿)[^。\n]{0,10}(?:应当|应该|可以|需要|建议|必须|宜)\s*(?:服用|口服|用药|服药|吃|贴|敷)"),
    re.compile(r"(?:你的|您的)\s*(?:病|症状|体质|病情)\s*(?:应当|应该|可以|需要|必须|宜)\s*(?:服用|口服|用药|服药|吃|贴|敷|按方|照方|煎服|剂量|每次|每日|每天)"),
)

# 古籍出处字段重新泄漏（结构化元数据行，而非正文中出现的普通词汇）
SOURCE_FIELD_LINE = re.compile(
    r"^\s*(?:出处|来源|來源|古籍出处|原书出处|source|Source|书序|页码|卷次|卷数|原书|书目|版本)\s*[:：]"
)

# 私人内部目录 / 账本 / API Key 泄漏
PRIVATE_DATA_PATTERNS = (
    re.compile(r"(?:^|[\\/]|\s)(?:state|store|registry)(?:[\\/]|$|\s)"),
    re.compile(r"\b账本\b"),
    re.compile(r"\bledger\b"),
    re.compile(r"\bapi[_-]?key\b", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{36}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
)

# 私人绝对路径
PRIVATE_PATH_PATTERNS = (
    re.compile(r"(?<![a-zA-Z])[A-Za-z]:[\\/](?![\\/])"),
    re.compile(r"(?:^|[\s'\"(])(?:/Users/|/home/|/root/|/private/|/var/|/tmp/|/etc/|/Library/)"),
    re.compile(r"\\Users\\|\\home\\|\\root\\"),
)

# 模板占位 / TBD / TODO
PLACEHOLDER_PATTERNS = (
    re.compile(r"\bTBD\b"),
    re.compile(r"\bTODO\b"),
    re.compile(r"\bFIXME\b"),
    re.compile(r"\bXXX\b"),
    re.compile(r"待补充|此处填写|Lorem ipsum|PLACEHOLDER|{{[\w\s-]+}}"),
)

WORKFLOW_PATH = ".github/workflows/validate-public-skill.yml"

# 治理/规则说明文档：必须举例说明"禁止的占位标记""私人路径""内部目录"等，
# 因此从占位/路径/内部数据字面扫描中豁免，避免自引用误报。
RULE_DOCS = {
    "CONTRIBUTING.md",
    "CONTRIBUTING.en.md",
    "GOVERNANCE.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "OWNER_REVIEW_GUIDE.md",
    "community/proposals/README.md",
    "community/proposals/TEMPLATE.md",
}

PROPOSAL_TEMPLATE_TEXT = """# 内容修订提案模板

> 修改公共学习单元内容时，必须先复制本模板为 `community/proposals/<proposal_id>.md`，
> 填写全部必填字段后再发起 Pull Request。删除公共学习单元必须由所有者批准。

- **proposal_id**：（必填，如 PR-2026-001）
- **target_public_id**：（必填，指向被修改卡片的 public_id，例如 MJ-xxxxxxxxxxxxxxxx）
- **修改类型**：（必填，如 白话润色 / 错字修正 / 分类调整 / 危险信号补充 / 错误决策链修订 / 删除）
- **当前内容**：（必填，粘贴拟修改的原文片段）
- **建议内容**：（必填，粘贴建议的新内容）
- **修改理由**：（必填）
- **安全影响**：（必填，填写 无 / 描述影响；涉及医疗安全、隐私或出处内容必须如实说明）
- **是否涉及功能变量**：（必填，是 / 否；若为是，建议内容必须包含 not_a_rule 说明）
- **not_a_rule确认**：（必填，若涉及功能变量填写「是，已标注 not_a_rule」；否则填写 不适用）
- **是否涉及个人诊疗建议**：（必填，是 / 否；必须为 否）
- **提交者GitHub账号**：（必填）
- **许可证确认**：（必填，填写「同意按 CC BY 4.0 发布本人有权授权的知识内容」。引用或引入古籍或第三方材料时，请注明来源及适用许可或使用依据。）
"""


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def _relative(root, path):
    return os.path.relpath(path, root).replace("\\", "/")


def _list_md_files(root, subdir):
    return [p for p in glob.glob(os.path.join(root, subdir, "**", "*.md"), recursive=True)]


class Result:
    """收集校验问题，保持确定性输出顺序。"""

    def __init__(self):
        self.errors = []  # (check, message)
        self.warnings = []

    def error(self, check, message):
        self.errors.append((check, message))

    def warn(self, check, message):
        self.warnings.append((check, message))

    def ok(self):
        return not self.errors

    def summary_lines(self):
        lines = []
        for check, msg in sorted(self.errors):
            lines.append("ERROR [%s] %s" % (check, msg))
        for check, msg in sorted(self.warnings):
            lines.append("WARN  [%s] %s" % (check, msg))
        lines.append("PASS" if self.ok() else "FAIL")
        return lines


def validate(repo_root, base_ref=None):
    result = Result()

    if not os.path.isdir(repo_root):
        result.error("repo", "仓库根目录不存在: %s" % repo_root)
        return result

    _check_skill_frontmatter(repo_root, result)
    _check_required_files(repo_root, result)
    _check_unit_counts(repo_root, result)
    _check_public_id_duplicates(repo_root, result)
    _check_markdown_links(repo_root, result)
    _check_empty_files(repo_root, result)
    _check_placeholders(repo_root, result)
    _check_private_paths(repo_root, result)
    _check_private_data_tokens(repo_root, result)
    _check_source_field_leak(repo_root, result)
    _check_disclaimer(repo_root, result)
    _check_not_a_rule(repo_root, result)
    _check_reader_prescriptions(repo_root, result)
    _check_proposal_format(repo_root, result)
    _check_workflow_security(repo_root, result)
    _check_codeowners(repo_root, result)
    _check_manifest_integrity(repo_root, result)

    if base_ref:
        _check_pr_deletions(repo_root, base_ref, result)

    return result


# ---------------------------------------------------------------------------
# 检查：SKILL.md frontmatter
# ---------------------------------------------------------------------------

def _check_skill_frontmatter(root, result):
    path = os.path.join(root, "SKILL.md")
    if not os.path.exists(path):
        result.error("skill-frontmatter", "缺少 SKILL.md")
        return
    text = _read_text(path)
    m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        result.error("skill-frontmatter", "SKILL.md 缺少有效 frontmatter（必须以 --- 开头）")
        return
    body = m.group(1)
    name = re.search(r"^name:\s*(.+)$", body, re.M)
    desc = re.search(r"^description:\s*(.+)$", body, re.M)
    if not name or not name.group(1).strip():
        result.error("skill-frontmatter", "SKILL.md frontmatter 缺少 name")
    if not desc or not desc.group(1).strip():
        result.error("skill-frontmatter", "SKILL.md frontmatter 缺少 description")


# ---------------------------------------------------------------------------
# 检查：必需文件存在
# ---------------------------------------------------------------------------

def _check_required_files(root, result):
    for rel in REQUIRED_ROOT_FILES:
        if not os.path.exists(os.path.join(root, rel)):
            result.error("required-files", "缺少必需文件: %s" % rel)


# ---------------------------------------------------------------------------
# 检查：公共学习单元数量与 manifest 一致
# ---------------------------------------------------------------------------

def _check_unit_counts(root, result):
    rm_path = os.path.join(root, "RELEASE_MANIFEST.json")
    pm_path = os.path.join(root, "public-manifest.json")
    if not os.path.exists(rm_path) or not os.path.exists(pm_path):
        return
    try:
        rm = json.loads(_read_text(rm_path))
    except Exception as exc:
        result.error("unit-count", "RELEASE_MANIFEST.json 无法解析: %s" % exc)
        return
    try:
        pm = json.loads(_read_text(pm_path))
    except Exception as exc:
        result.error("unit-count", "public-manifest.json 无法解析: %s" % exc)
        return

    expected = rm.get("public_unit_count")
    card_counts = rm.get("card_counts") or {}
    count_sum = sum(card_counts.values())

    # 磁盘上的卡片文件数
    disk_count = sum(len(glob.glob(os.path.join(root, "references", d, "*.md"))) for d in CARD_DIRS)

    if expected is not None and expected != count_sum:
        result.error("unit-count", "RELEASE_MANIFEST public_unit_count=%s 与 card_counts 之和=%s 不一致" % (expected, count_sum))
    if expected is not None and disk_count != expected:
        result.error("unit-count", "磁盘卡片文件数=%s 与 manifest public_unit_count=%s 不一致" % (disk_count, expected))

    # public-manifest 中的 public_eligible 数量
    eligible = 0
    for unit in pm.get("units", []):
        if unit.get("public_eligible") and unit.get("card_path"):
            eligible += 1
    if expected is not None and eligible != expected:
        result.error("unit-count", "public-manifest public_eligible 数=%s 与 manifest public_unit_count=%s 不一致" % (eligible, expected))

    # 每个 public_eligible 单元对应的卡片文件必须存在
    for unit in pm.get("units", []):
        if not (unit.get("public_eligible") and unit.get("card_path")):
            continue
        card = os.path.join(root, unit["card_path"])
        if not os.path.exists(card):
            result.error("unit-count", "manifest 单元缺失卡片文件: %s" % unit["card_path"])


# ---------------------------------------------------------------------------
# 检查：public_id 无重复
# ---------------------------------------------------------------------------

def _check_public_id_duplicates(root, result):
    seen = {}
    for d in CARD_DIRS:
        for p in glob.glob(os.path.join(root, "references", d, "*.md")):
            pid = os.path.splitext(os.path.basename(p))[0]
            if pid in seen:
                result.error("public-id", "public_id 重复: %s (%s 与 %s)" % (pid, seen[pid], _relative(root, p)))
            else:
                seen[pid] = _relative(root, p)
    # 与 public-manifest item_id 交叉校验
    pm_path = os.path.join(root, "public-manifest.json")
    if os.path.exists(pm_path):
        try:
            pm = json.loads(_read_text(pm_path))
        except Exception:
            pm = {}
        for unit in pm.get("units", []):
            pid = unit.get("item_id")
            if not pid:
                continue
            if pid in seen and unit.get("card_path"):
                expected = os.path.join(root, unit["card_path"])
                actual = os.path.join(root, "references", *pid.split("__")[0:1])  # 仅启发式提示
                _ = expected
                _ = actual
            if unit.get("public_eligible") and unit.get("card_path"):
                card_pid = os.path.splitext(os.path.basename(unit["card_path"]))[0]
                if card_pid != pid:
                    result.error("public-id", "manifest item_id=%s 与 card_path 文件名 %s 不一致" % (pid, card_pid))


# ---------------------------------------------------------------------------
# 检查：Markdown 链接无损坏
# ---------------------------------------------------------------------------

def _check_markdown_links(root, result):
    link_re = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    for p in _list_md_files(root, "references"):
        rel = _relative(root, p)
        text = _read_text(p)
        base = os.path.dirname(p)
        for m in link_re.finditer(text):
            target = m.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = target.split("#")[0].strip()
            if not target_path:
                continue
            resolved = os.path.normpath(os.path.join(base, target_path))
            if not os.path.exists(resolved):
                result.error("links", "断链 %s -> %s" % (rel, target))


# ---------------------------------------------------------------------------
# 检查：空文件为 0
# ---------------------------------------------------------------------------

def _check_empty_files(root, result):
    for pattern in ("references/**/*.md", "tools/*.py", "tests/*.py", "community/**/*.md", ".github/**/*.yml", ".github/**/*.md", "*.md", "*.json"):
        for p in glob.glob(os.path.join(root, pattern), recursive=True):
            if os.path.getsize(p) == 0:
                result.error("empty-files", "空文件: %s" % _relative(root, p))


# ---------------------------------------------------------------------------
# 检查：禁止 TBD/TODO/模板占位
# ---------------------------------------------------------------------------

def _check_placeholders(root, result):
    targets = (
        _list_md_files(root, "references")
        + glob.glob(os.path.join(root, "*.md"))
        + glob.glob(os.path.join(root, "community", "**", "*.md"), recursive=True)
    )
    for p in targets:
        rel = _relative(root, p)
        if rel in RULE_DOCS:
            continue
        text = _read_text(p)
        for pat in PLACEHOLDER_PATTERNS:
            m = pat.search(text)
            if m:
                result.error("placeholders", "发现占位/未完成标记 %r 于 %s" % (m.group(0), rel))
                break


# ---------------------------------------------------------------------------
# 检查：禁止私人绝对路径
# ---------------------------------------------------------------------------

def _check_private_paths(root, result):
    targets = (
        _list_md_files(root, "references")
        + glob.glob(os.path.join(root, "*.md"))
        + glob.glob(os.path.join(root, "community", "**", "*.md"), recursive=True)
    )
    for p in targets:
        rel = _relative(root, p)
        if rel in RULE_DOCS:
            continue
        text = _read_text(p)
        for line_no, line in enumerate(text.splitlines(), 1):
            for pat in PRIVATE_PATH_PATTERNS:
                m = pat.search(line)
                if m:
                    result.error("private-paths", "私人绝对路径 %r 于 %s:%d" % (m.group(0), rel, line_no))
                    break


# ---------------------------------------------------------------------------
# 检查：禁止 state/store/registry/账本/API Key
# ---------------------------------------------------------------------------

def _check_private_data_tokens(root, result):
    md_files = _list_md_files(root, "references") + [os.path.join(root, "SKILL.md"), os.path.join(root, "README.md")]
    for p in md_files:
        if not os.path.exists(p):
            continue
        rel = _relative(root, p)
        text = _read_text(p)
        for line_no, line in enumerate(text.splitlines(), 1):
            for pat in PRIVATE_DATA_PATTERNS:
                m = pat.search(line)
                if m:
                    result.error("private-data", "私人数据/密钥模式 %r 于 %s:%d" % (m.group(0), rel, line_no))
                    break


# ---------------------------------------------------------------------------
# 检查：古籍出处字段不得重新泄漏
# ---------------------------------------------------------------------------

def _check_source_field_leak(root, result):
    for p in _list_md_files(root, "references"):
        rel = _relative(root, p)
        text = _read_text(p)
        for line_no, line in enumerate(text.splitlines(), 1):
            if SOURCE_FIELD_LINE.match(line):
                result.error("source-leak", "古籍出处字段泄漏 %r 于 %s:%d" % (line.strip()[:40], rel, line_no))


# ---------------------------------------------------------------------------
# 检查：固定免责声明存在（所有卡片）
# ---------------------------------------------------------------------------

def _check_disclaimer(root, result):
    for d in CARD_DIRS:
        for p in glob.glob(os.path.join(root, "references", d, "*.md")):
            text = _read_text(p)
            if DISCLAIMER_FRAGMENT not in text:
                result.error("disclaimer", "缺少固定免责声明于 %s" % _relative(root, p))


# ---------------------------------------------------------------------------
# 检查：功能变量内容包含 not_a_rule
# ---------------------------------------------------------------------------

def _check_not_a_rule(root, result):
    for d in CARD_DIRS:
        for p in glob.glob(os.path.join(root, "references", d, "*.md")):
            text = _read_text(p)
            if "功能变量" in text and NOT_A_RULE_FRAGMENT not in text:
                result.error("not-a-rule", "含功能变量的卡片缺少 not_a_rule: %s" % _relative(root, p))


# ---------------------------------------------------------------------------
# 检查：新增内容不得出现面向读者的个人诊断/处方/剂量指令
# ---------------------------------------------------------------------------

def _check_reader_prescriptions(root, result):
    for p in _list_md_files(root, "references"):
        rel = _relative(root, p)
        text = _read_text(p)
        for line_no, line in enumerate(text.splitlines(), 1):
            for pat in READER_PRESCRIPTION_PATTERNS:
                m = pat.search(line)
                if m:
                    result.error("reader-prescription", "面向读者的诊疗/处方/剂量指令 %r 于 %s:%d" % (m.group(0)[:40], rel, line_no))
                    break


# ---------------------------------------------------------------------------
# 检查：community proposal 格式有效
# ---------------------------------------------------------------------------

def _check_proposal_format(root, result):
    proposals_dir = os.path.join(root, "community", "proposals")
    if not os.path.isdir(proposals_dir):
        result.error("proposal-format", "缺少 community/proposals 目录")
        return
    for p in sorted(glob.glob(os.path.join(proposals_dir, "*.md"))):
        name = os.path.basename(p)
        if name in ("README.md", "TEMPLATE.md"):
            continue
        rel = _relative(root, p)
        text = _read_text(p)
        for field in REQUIRED_PROPOSAL_FIELDS:
            pattern = re.compile(r"(?:^|\n)\s*(?:[-*]\s*)?(?:\*\*)?%s\s*(?:[:：])\s*(\S)" % re.escape(field), re.M)
            m = pattern.search(text)
            if not m or not m.group(1).strip():
                result.error("proposal-format", "提案 %s 缺少必填字段 %s" % (rel, field))


# ---------------------------------------------------------------------------
# 检查：GitHub Actions 安全性
# ---------------------------------------------------------------------------

def _check_workflow_security(root, result):
    wf = os.path.join(root, WORKFLOW_PATH)
    if not os.path.exists(wf):
        result.error("workflow-security", "缺少 workflow: %s" % WORKFLOW_PATH)
        return
    text = _read_text(wf)

    if "pull_request_target" in text:
        result.error("workflow-security", "禁止使用 pull_request_target")
    if "secrets." in text:
        result.error("workflow-security", "禁止在 workflow 中使用 secrets")
    if re.search(r"\bpermissions\s*:", text) is None:
        result.error("workflow-security", "workflow 缺少 permissions 块（必须包含 contents: read）")
    else:
        m = re.search(r"contents\s*:\s*(read|none)", text)
        if not m:
            result.error("workflow-security", "workflow permissions 未设置 contents: read")
    if "contents: write" in text or "contents: none" in text:
        result.error("workflow-security", "workflow 不得设置 contents 为 write/none")

    # 禁止执行来自 PR 的任意安装脚本
    install_hint = re.compile(
        r"(?:pip\s+install|npm\s+(?:install|ci)|curl\s+|wget\s+|Invoke-WebRequest|choco\s+install|apt-get\s+install|brew\s+install|setup-[a-z]+@)",
        re.IGNORECASE,
    )
    for line_no, line in enumerate(text.splitlines(), 1):
        if "run:" in line and install_hint.search(line):
            result.error("workflow-security", "禁止安装脚本: %s:%d %s" % (WORKFLOW_PATH, line_no, line.strip()[:60]))

    # 必须使用仓库内 Python 标准库验证器
    if "validate_public_skill.py" not in text:
        result.error("workflow-security", "workflow 必须调用 tools/validate_public_skill.py")
    if "pull_request" not in text:
        result.error("workflow-security", "workflow 必须在 pull_request 上运行")

    # 检查名固定
    if CHECK_NAME not in text:
        result.error("workflow-security", "workflow 检查名必须为 %s" % CHECK_NAME)


# ---------------------------------------------------------------------------
# 检查：CODEOWNERS
# ---------------------------------------------------------------------------

def _check_codeowners(root, result):
    path = os.path.join(root, "CODEOWNERS")
    if not os.path.exists(path):
        result.error("codeowners", "缺少 CODEOWNERS")
        return
    text = _read_text(path)
    if not re.search(r"^\*\s+@%s\s*$" % re.escape(OWNER), text, re.M):
        result.error("codeowners", "CODEOWNERS 未将全部文件默认指派给 @%s" % OWNER)


# ---------------------------------------------------------------------------
# 检查：RELEASE_MANIFEST files_sha256 与磁盘一致（不制造递归哈希）
# ---------------------------------------------------------------------------

def _check_manifest_integrity(root, result):
    rm_path = os.path.join(root, "RELEASE_MANIFEST.json")
    if not os.path.exists(rm_path):
        return
    try:
        rm = json.loads(_read_text(rm_path))
    except Exception as exc:
        result.error("manifest-integrity", "RELEASE_MANIFEST.json 无法解析: %s" % exc)
        return
    files_sha = rm.get("files_sha256") or {}
    for rel, expected in sorted(files_sha.items()):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            result.error("manifest-integrity", "manifest 记录的文件缺失: %s" % rel)
            continue
        actual = _sha256_file(path)
        if actual != expected:
            result.error("manifest-integrity", "文件 SHA256 不一致: %s" % rel)

    # 所有 references 下的 .md 必须登记在 manifest 中
    for p in _list_md_files(root, "references"):
        rel = _relative(root, p)
        if rel not in files_sha:
            result.error("manifest-integrity", "references 文件未登记在 manifest: %s" % rel)

    # manifest 自身不应对自己递归哈希（避免递归不一致）
    if "RELEASE_MANIFEST.json" in files_sha:
        result.error("manifest-integrity", "RELEASE_MANIFEST.json 不得登记自身哈希（避免递归）")


# ---------------------------------------------------------------------------
# PR 模式：不得删除安全边界 / SKILL.md / 公共学习单元
# ---------------------------------------------------------------------------

def _git(root, *args):
    try:
        proc = subprocess.run(
            ["git", "-C", root, *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        return proc
    except Exception as exc:
        return None


def _check_pr_deletions(root, base_ref, result):
    proc = _git(root, "diff", "--name-status", base_ref, "HEAD")
    if proc is None or proc.returncode != 0:
        result.error("pr-deletions", "无法计算 PR diff（git diff %s HEAD 失败）" % base_ref)
        return

    deleted = []
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if not parts:
            continue
        status = parts[0]
        # D=deleted; R=renamed（旧路径视为删除）；C=copy 不影响旧路径
        if status.startswith("D"):
            if len(parts) > 1 and parts[1]:
                deleted.append(parts[1].replace("\\", "/"))
        elif status.startswith("R"):
            if len(parts) > 1 and parts[1]:
                deleted.append(parts[1].replace("\\", "/"))

    for rel in deleted:
        if rel == "SKILL.md":
            result.error("pr-deletions", "不得删除 SKILL.md")
        if rel in SECURITY_BOUNDARY_FILES:
            result.error("pr-deletions", "不得删除安全边界文件: %s" % rel)

        # 公共学习单元（references 内容目录下的卡片）
        is_card = rel.startswith("references/") and rel.count("/") == 2 and rel.rsplit("/", 1)[0].rsplit("/", 1)[-1] in CARD_DIRS
        if is_card:
            pid = os.path.splitext(os.path.basename(rel))[0]
            if not _has_owner_approval(root, pid):
                result.error(
                    "pr-deletions",
                    "删除公共学习单元 %s 需要所有者批准的变更标记（community/proposals 中 target_public_id=%s 且 owner_approval: true、approved_by: %s）"
                    % (rel, pid, OWNER),
                )


def _has_owner_approval(root, public_id):
    proposals_dir = os.path.join(root, "community", "proposals")
    if not os.path.isdir(proposals_dir):
        return False
    for p in glob.glob(os.path.join(proposals_dir, "*.md")):
        if os.path.basename(p) in ("README.md", "TEMPLATE.md"):
            continue
        text = _read_text(p)
        if "owner_approval" not in text or "approved_by" not in text:
            continue
        if public_id not in text:
            continue
        if not re.search(r"owner_approval\s*[:：]\s*(true|True|TRUE|是|yes|Yes)", text):
            continue
        if not re.search(r"approved_by\s*[:：]\s*@?%s\b" % re.escape(OWNER), text):
            continue
        return True
    return False


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(description="公共仓库离线验证器")
    parser.add_argument("--repo", default=os.getcwd(), help="仓库根目录")
    parser.add_argument("--base-ref", default=None, help="PR 基线 commit（可选）")
    args = parser.parse_args(argv)

    result = validate(args.repo, base_ref=args.base_ref)
    print("\n".join(result.summary_lines()))
    return 0 if result.ok() else 1


if __name__ == "__main__":
    sys.exit(main())

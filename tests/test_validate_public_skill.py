# -*- coding: utf-8 -*-
"""自动测试：公共仓库验证器 tools/validate_public_skill.py。

覆盖自动检查要求：
- SKILL.md frontmatter 有效
- README、LICENSE、RELEASE_MANIFEST 存在
- 公共学习单元数量与 manifest 一致
- public_id 无重复
- Markdown 链接无损坏
- 空文件为 0
- 禁止 TBD/TODO 和模板占位
- 禁止私人绝对路径
- 禁止 state/store/registry/账本/API Key
- 禁止古籍出处字段重新泄漏
- 固定免责声明存在
- 功能变量内容包含 not_a_rule
- 新增内容不得出现面向读者的个人诊断/处方/剂量指令
- community proposal 格式有效
- contributor 不能通过 PR 删除安全边界
- 不能删除 SKILL.md
- 不能减少现有 2709 个公共学习单元（除非所有者批准变更标记）
- GitHub Actions 必须设置 contents: read
- 禁止 pull_request_target
- 禁止在 workflow 中使用 secret
- 禁止执行来自 PR 的任意安装脚本
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import textwrap

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS_DIR = os.path.join(REPO_ROOT, "tools")
sys.path.insert(0, TOOLS_DIR)

import validate_public_skill as v  # noqa: E402

UNIT_COUNT = 2709


# ---------------------------------------------------------------------------
# Fixtures / helpers
# ---------------------------------------------------------------------------

def sha256_of(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_valid_repo(root):
    """构建一个可通过验证器全部检查的最小合法仓库。"""
    os.makedirs(os.path.join(root, "references", "warning-cases"), exist_ok=True)
    os.makedirs(os.path.join(root, "references", "medical-discourses"), exist_ok=True)
    os.makedirs(os.path.join(root, "references", "evidence-fragments"), exist_ok=True)
    os.makedirs(os.path.join(root, "references", "collections"), exist_ok=True)
    os.makedirs(os.path.join(root, "references", "by-error-type"), exist_ok=True)
    os.makedirs(os.path.join(root, "community", "proposals"), exist_ok=True)
    os.makedirs(os.path.join(root, ".github", "ISSUE_TEMPLATE"), exist_ok=True)
    os.makedirs(os.path.join(root, ".github", "workflows"), exist_ok=True)
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)

    skill = textwrap.dedent("""\
        ---
        name: test-skill
        description: 测试用 SKILL。
        ---

        # 测试
        """)
    readme = "# 测试仓库\n\n学习用。"
    license_ = textwrap.dedent("""\
        Creative Commons Attribution 4.0 International
        (CC BY 4.0)
        """)

    disclaimer = "AI整理，未经临床同行评审。本内容仅用于学习与风险警示，不构成诊断、处方、剂量或治疗建议。请勿模仿古方用药。"
    notarule = "not_a_rule：功能变量启示为待验证假设，不构成医学规则。"

    card_warning = (
        "# 轩辕有承·误治医案警示卡\n\n## 古籍原文\n\n古文本。\n\n"
        "## 白话讲述\n\n白话。\n\n## 功能变量启示\n\n" + notarule + "\n\n"
        "## 医疗免责声明\n\n" + disclaimer + "\n"
    )
    card_discourse = (
        "# 轩辕有承·医论辨误卡\n\n## 医论主题\n\n误治\n\n"
        "## 功能变量启示\n\n" + notarule + "\n\n"
        "## 免责声明\n\n" + disclaimer + "\n"
    )

    with open(os.path.join(root, "SKILL.md"), "w", encoding="utf-8") as f:
        f.write(skill)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)
    with open(os.path.join(root, "LICENSE"), "w", encoding="utf-8") as f:
        f.write(license_)
    with open(os.path.join(root, "LICENSE-CODE"), "w", encoding="utf-8") as f:
        f.write("MIT License\n")
    with open(os.path.join(root, "references", "warning-cases", "MJ-aaa.md"), "w", encoding="utf-8") as f:
        f.write(card_warning)
    with open(os.path.join(root, "references", "medical-discourses", "MJ-bbb.md"), "w", encoding="utf-8") as f:
        f.write(card_discourse)
    with open(os.path.join(root, "references", "by-error-type", "by-error-type.md"), "w", encoding="utf-8") as f:
        f.write("# 按误治方式检索\n\n- **误下**（1）：MJ-aaa\n")

    # 导航文件
    with open(os.path.join(root, "references", "index.md"), "w", encoding="utf-8") as f:
        f.write("# 全量索引\n\n- [A](warning-cases/MJ-aaa.md)\n- [B](medical-discourses/MJ-bbb.md)\n")
    with open(os.path.join(root, "references", "overview.md"), "w", encoding="utf-8") as f:
        f.write("# 概览\n\n{}".format(UNIT_COUNT))
    with open(os.path.join(root, "references", "taxonomy.md"), "w", encoding="utf-8") as f:
        f.write("# 分类\n")

    # 治理文件
    for name, content in {
        "CONTRIBUTING.md": "# 贡献指南\n\n如何贡献。",
        "CONTRIBUTING.en.md": "# Contributing\n\nHow to contribute.",
        "GOVERNANCE.md": "# 治理\n\n项目发起人与总编辑：轩辕有承；GitHub账号：xuanyuanyoucheng。",
        "CODE_OF_CONDUCT.md": "# 行为准则\n\n友善尊重。",
        "SECURITY.md": "# 安全\n\n发现泄漏请通过 GitHub Security Advisory 报告。",
        "CODEOWNERS": "* @xuanyuanyoucheng",
        "CHANGELOG.md": "# 变更记录\n\n## V2.1\n\n公开基线。",
        "OWNER_REVIEW_GUIDE.md": "# 所有者审查指南\n\n不要直接点 Merge。",
    }.items():
        with open(os.path.join(root, name), "w", encoding="utf-8") as f:
            f.write(content)

    with open(os.path.join(root, "community", "proposals", "README.md"), "w", encoding="utf-8") as f:
        f.write("# 内容修订提案\n\n如何提案。")
    with open(os.path.join(root, "community", "proposals", "TEMPLATE.md"), "w", encoding="utf-8") as f:
        f.write(v.PROPOSAL_TEMPLATE_TEXT)

    with open(os.path.join(root, ".github", "PULL_REQUEST_TEMPLATE.md"), "w", encoding="utf-8") as f:
        f.write("# PR 模板\n\n勾选项。")
    for name, content in {
        "card-correction.yml": "name: card-correction\ndescription: 卡片勘误\n",
        "skill-improvement.yml": "name: skill-improvement\ndescription: SKILL 改进\n",
        "security-report.yml": "name: security-report\ndescription: 安全报告\n",
        "config.yml": "blank_issues_enabled: false\n",
    }.items():
        with open(os.path.join(root, ".github", "ISSUE_TEMPLATE", name), "w", encoding="utf-8") as f:
            f.write(content)

    workflow = textwrap.dedent("""\
        name: validate-public-skill

        on:
          pull_request:
          push:
            branches: [main]

        permissions:
          contents: read

        jobs:
          validate-public-skill:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4
              - name: Validate
                run: python tools/validate_public_skill.py --repo "$PWD"
        """)
    with open(os.path.join(root, ".github", "workflows", "validate-public-skill.yml"), "w", encoding="utf-8") as f:
        f.write(workflow)

    with open(os.path.join(root, "tools", "validate_public_skill.py"), "w", encoding="utf-8") as f:
        f.write("# validator placeholder\n")

    # manifests（fixture 内部使用与真实仓库相同的契约）
    public_units = [
        {
            "item_id": "MJ-aaa",
            "kind": "parent",
            "source_case_id": "MJ-aaa",
            "content_type": "verified_mistreatment_case",
            "public_form": "warning_case_card",
            "public_eligible": True,
            "reason": "",
            "card_path": "references/warning-cases/MJ-aaa.md",
            "title": "A",
        },
        {
            "item_id": "MJ-bbb",
            "kind": "parent",
            "source_case_id": "MJ-bbb",
            "content_type": "mistreatment_discourse",
            "public_form": "discourse_card",
            "public_eligible": True,
            "reason": "",
            "card_path": "references/medical-discourses/MJ-bbb.md",
            "title": "B",
        },
    ]
    with open(os.path.join(root, "public-manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"build_version": "v2.1", "ts": "2026-01-01T00:00:00Z", "units": public_units}, f, ensure_ascii=False, indent=2)

    _rewrite_release_manifest(root, card_counts={
        "warning_case_card": 1, "discourse_card": 1,
        "evidence_card": 0, "collection_overview": 0,
    })
    return root


def _rewrite_release_manifest(root, card_counts, extra_sha=None):
    """重写 RELEASE_MANIFEST.json 的 files_sha256（跳过 .git 与隐藏目录）。"""
    files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for fn in filenames:
            if fn == "RELEASE_MANIFEST.json":
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace("\\", "/")
            files[rel] = hashlib.sha256(open(full, "rb").read()).hexdigest()
    if extra_sha:
        files.update(extra_sha)
    total = sum(card_counts.values())
    manifest = {
        "build_version": "v2.1",
        "parent_count": 2,
        "derived_card_count": 0,
        "derived_private_only": 0,
        "card_counts": card_counts,
        "public_unit_count": total,
        "private_only_reason_counts": {},
        "files_sha256": files,
        "note": "fixture",
    }
    with open(os.path.join(root, "RELEASE_MANIFEST.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)


def run_validator(repo_root, base_ref=None):
    """以独立子进程运行验证器，返回 (returncode, stdout)。"""
    args = [sys.executable, os.path.join(TOOLS_DIR, "validate_public_skill.py"), "--repo", repo_root]
    if base_ref:
        args += ["--base-ref", base_ref]
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout + proc.stderr


# ---------------------------------------------------------------------------
# RED 阶段先行的失败测试：当前仓库缺少社区治理文件
# ---------------------------------------------------------------------------

class TestCommunityGovernanceRed:
    def test_contributing_md_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "CONTRIBUTING.md"))

    def test_governance_md_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "GOVERNANCE.md"))

    def test_code_of_conduct_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "CODE_OF_CONDUCT.md"))

    def test_security_md_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "SECURITY.md"))

    def test_codeowners_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "CODEOWNERS"))

    def test_changelog_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "CHANGELOG.md"))

    def test_contributing_en_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "CONTRIBUTING.en.md"))

    def test_owner_review_guide_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "OWNER_REVIEW_GUIDE.md"))

    def test_proposals_dir_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, "community", "proposals", "README.md"))
        assert os.path.exists(os.path.join(REPO_ROOT, "community", "proposals", "TEMPLATE.md"))

    def test_pr_template_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, ".github", "PULL_REQUEST_TEMPLATE.md"))

    def test_issue_templates_missing_now(self):
        for name in ("card-correction.yml", "skill-improvement.yml", "security-report.yml", "config.yml"):
            assert os.path.exists(os.path.join(REPO_ROOT, ".github", "ISSUE_TEMPLATE", name)), name

    def test_workflow_missing_now(self):
        assert os.path.exists(os.path.join(REPO_ROOT, ".github", "workflows", "validate-public-skill.yml"))


# ---------------------------------------------------------------------------
# 验证器功能测试（fixture 仓库）
# ---------------------------------------------------------------------------

@pytest.fixture
def repo(tmp_path):
    return build_valid_repo(str(tmp_path))


class TestRealPublicRepo:
    """对真实公共仓库运行验证器，确保公开基线永远可通过。"""

    def test_real_repo_passes(self):
        code, out = run_validator(REPO_ROOT)
        assert code == 0, out

    def test_real_repo_unit_count_is_2709(self):
        with open(os.path.join(REPO_ROOT, "RELEASE_MANIFEST.json"), encoding="utf-8") as f:
            rm = json.load(f)
        assert rm["public_unit_count"] == UNIT_COUNT
        assert sum(rm["card_counts"].values()) == UNIT_COUNT

    def test_real_repo_has_owner_marker_convention(self):
        marker = os.path.join(REPO_ROOT, "community", "proposals", "TEMPLATE.md")
        assert os.path.exists(marker)


class TestValidatorPassOnValid:
    def test_valid_repo_passes(self, repo):
        code, out = run_validator(repo)
        assert code == 0, out

    def test_valid_repo_is_deterministic(self, repo):
        code1, out1 = run_validator(repo)
        code2, out2 = run_validator(repo)
        assert code1 == code2 == 0
        assert out1 == out2


class TestSkillFrontmatter:
    def test_missing_skill(self, repo):
        os.remove(os.path.join(repo, "SKILL.md"))
        code, out = run_validator(repo)
        assert code != 0
        assert "SKILL.md" in out

    def test_invalid_frontmatter(self, repo):
        with open(os.path.join(repo, "SKILL.md"), "w", encoding="utf-8") as f:
            f.write("# no frontmatter\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "frontmatter" in out.lower() or "SKILL" in out


class TestRequiredFiles:
    def test_missing_readme(self, repo):
        os.remove(os.path.join(repo, "README.md"))
        code, out = run_validator(repo)
        assert code != 0
        assert "README" in out

    @pytest.mark.parametrize("filename", ["LICENSE", "LICENSE-CODE"])
    def test_missing_license(self, repo, filename):
        os.remove(os.path.join(repo, filename))
        code, out = run_validator(repo)
        assert code != 0
        assert f"ERROR [required-files] 缺少必需文件: {filename}" in out

    def test_missing_release_manifest(self, repo):
        os.remove(os.path.join(repo, "RELEASE_MANIFEST.json"))
        code, out = run_validator(repo)
        assert code != 0
        assert "RELEASE_MANIFEST" in out


class TestUnitCount:
    def test_removing_card_changes_count(self, repo):
        os.remove(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"))
        _rewrite_release_manifest(repo, card_counts={
            "warning_case_card": 1, "discourse_card": 1,
            "evidence_card": 0, "collection_overview": 0,
        }, extra_sha={"references/warning-cases/MJ-aaa.md": "0" * 64})
        code, out = run_validator(repo)
        assert code != 0
        assert "2709" in out or "unit" in out.lower()


class TestPublicId:
    def test_duplicate_public_id(self, repo):
        # 在另一个目录创建同名卡片，制造 public_id 重复
        with open(os.path.join(repo, "references", "warning-cases", "MJ-bbb.md"), "w", encoding="utf-8") as f:
            f.write("# dup\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "public_id" in out.lower()


class TestLinks:
    def test_broken_link(self, repo):
        with open(os.path.join(repo, "references", "index.md"), "a", encoding="utf-8") as f:
            f.write("- [断链](references/warning-cases/DOES-NOT-EXIST.md)\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "link" in out.lower()


class TestEmptyFiles:
    def test_empty_md_file(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "w", encoding="utf-8") as f:
            f.write("")
        code, out = run_validator(repo)
        assert code != 0
        assert "empty" in out.lower()


class TestPlaceholders:
    def test_todo_present(self, repo):
        with open(os.path.join(repo, "SKILL.md"), "a", encoding="utf-8") as f:
            f.write("\nTODO\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "TODO" in out


class TestPrivatePaths:
    def test_windows_absolute_path(self, repo):
        with open(os.path.join(repo, "README.md"), "a", encoding="utf-8") as f:
            f.write("\nC:\\Users\\secret\\state\n")
        code, out = run_validator(repo)
        assert code != 0


class TestPrivateDataTokens:
    def test_state_token(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("\n内部目录 state/xxx 不得泄漏\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "state" in out.lower()

    def test_registry_token(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("\nregistry 泄漏\n")
        code, out = run_validator(repo)
        assert code != 0

    def test_ledger_token(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("\n账本 ledger 泄漏\n")
        code, out = run_validator(repo)
        assert code != 0

    def test_api_key_pattern(self, repo):
        with open(os.path.join(repo, "README.md"), "a", encoding="utf-8") as f:
            f.write("\napi_key = sk-1234567890abcdef\n")
        code, out = run_validator(repo)
        assert code != 0


class TestSourceFieldLeak:
    def test_source_field(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("\n出处：某古籍\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "出处" in out


class TestDisclaimer:
    def test_missing_disclaimer(self, repo):
        with open(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"), "r", encoding="utf-8") as f:
            content = f.read()
        content = content.replace("不构成诊断、处方、剂量或治疗建议", "")
        with open(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"), "w", encoding="utf-8") as f:
            f.write(content)
        _rewrite_release_manifest(repo, card_counts={
            "warning_case_card": 1, "discourse_card": 1,
            "evidence_card": 0, "collection_overview": 0,
        })
        code, out = run_validator(repo)
        assert code != 0
        assert "disclaimer" in out.lower() or "免责" in out


class TestNotARule:
    def test_missing_not_a_rule(self, repo):
        with open(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"), "r", encoding="utf-8") as f:
            content = f.read()
        content = content.replace("not_a_rule", "")
        with open(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"), "w", encoding="utf-8") as f:
            f.write(content)
        _rewrite_release_manifest(repo, card_counts={
            "warning_case_card": 1, "discourse_card": 1,
            "evidence_card": 0, "collection_overview": 0,
        })
        code, out = run_validator(repo)
        assert code != 0
        assert "not_a_rule" in out


class TestReaderPrescription:
    def test_reader_prescription(self, repo):
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("\n你应当每次服用 10 克。\n")
        code, out = run_validator(repo)
        assert code != 0


class TestProposalFormat:
    def test_invalid_proposal(self, repo):
        with open(os.path.join(repo, "community", "proposals", "PR-0001.md"), "w", encoding="utf-8") as f:
            f.write("# 提案\n\n内容不全。")
        code, out = run_validator(repo)
        assert code != 0
        assert "proposal" in out.lower() or "提案" in out


class TestWorkflowSecurity:
    def test_workflow_uses_pull_request_target(self, repo):
        path = os.path.join(repo, ".github", "workflows", "validate-public-skill.yml")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.replace("pull_request:", "pull_request_target:"))
        code, out = run_validator(repo)
        assert code != 0
        assert "pull_request_target" in out

    def test_workflow_missing_permissions(self, repo):
        path = os.path.join(repo, ".github", "workflows", "validate-public-skill.yml")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.replace("permissions:\n  contents: read\n", ""))
        code, out = run_validator(repo)
        assert code != 0
        assert "contents" in out

    def test_workflow_uses_secret(self, repo):
        path = os.path.join(repo, ".github", "workflows", "validate-public-skill.yml")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(content + "\n            env:\n              TOKEN: ${{ secrets.MY_TOKEN }}\n")
        code, out = run_validator(repo)
        assert code != 0
        assert "secret" in out.lower()

    def test_workflow_runs_install_script(self, repo):
        path = os.path.join(repo, ".github", "workflows", "validate-public-skill.yml")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(content + "\n              run: pip install evil && curl x\n")
        code, out = run_validator(repo)
        assert code != 0


class TestPrChecks:
    def _git(self, repo, *args):
        proc = subprocess.run(
            ["git", "-C", repo, *args],
            capture_output=True, text=True, encoding="utf-8",
        )
        assert proc.returncode == 0, (args, proc.stderr)
        return proc.stdout.strip()

    def _make_git_repo(self, repo):
        self._git(repo, "init", "-q", "-b", "main")
        self._git(repo, "add", "-A")
        self._git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "base")
        return self._git(repo, "rev-parse", "HEAD")

    def test_delete_skill_fails(self, tmp_path):
        repo = build_valid_repo(str(tmp_path))
        base = self._make_git_repo(repo)
        os.remove(os.path.join(repo, "SKILL.md"))
        self._git(repo, "add", "-A")
        self._git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "delete skill")
        code, out = run_validator(repo, base_ref=base)
        assert code != 0
        assert "SKILL.md" in out

    def test_delete_card_fails_without_marker(self, tmp_path):
        repo = build_valid_repo(str(tmp_path))
        base = self._make_git_repo(repo)
        os.remove(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"))
        _rewrite_release_manifest(repo, card_counts={
            "warning_case_card": 1, "discourse_card": 1,
            "evidence_card": 0, "collection_overview": 0,
        }, extra_sha={"references/warning-cases/MJ-aaa.md": "0" * 64})
        self._git(repo, "add", "-A")
        self._git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "delete card")
        code, out = run_validator(repo, base_ref=base)
        assert code != 0
        assert "MJ-aaa" in out

    def test_delete_card_with_owner_marker_passes(self, tmp_path):
        repo = build_valid_repo(str(tmp_path))
        base = self._make_git_repo(repo)
        os.remove(os.path.join(repo, "references", "warning-cases", "MJ-aaa.md"))
        # 同步更新导航文件，避免断链
        with open(os.path.join(repo, "references", "index.md"), "w", encoding="utf-8") as f:
            f.write("# 全量索引\n\n- [B](medical-discourses/MJ-bbb.md)\n")
        with open(os.path.join(repo, "references", "by-error-type", "by-error-type.md"), "w", encoding="utf-8") as f:
            f.write("# 按误治方式检索\n\n- **误下**（1）：MJ-bbb\n")
        # 同步更新 public-manifest 与 RELEASE_MANIFEST，保持契约一致
        with open(os.path.join(repo, "public-manifest.json"), "w", encoding="utf-8") as f:
            json.dump({
                "build_version": "v2.1", "ts": "2026-01-01T00:00:00Z",
                "units": [{
                    "item_id": "MJ-bbb", "kind": "parent", "source_case_id": "MJ-bbb",
                    "content_type": "mistreatment_discourse", "public_form": "discourse_card",
                    "public_eligible": True, "reason": "", "card_path": "references/medical-discourses/MJ-bbb.md",
                    "title": "B",
                }],
            }, f, ensure_ascii=False, indent=2)
        _rewrite_release_manifest(repo, card_counts={
            "warning_case_card": 0, "discourse_card": 1,
            "evidence_card": 0, "collection_overview": 0,
        })
        marker = os.path.join(repo, "community", "proposals", "PR-OWNER.md")
        with open(marker, "w", encoding="utf-8") as f:
            f.write(
                "proposal_id: PR-OWNER\ntarget_public_id: MJ-aaa\n"
                "修改类型: 删除\n当前内容: x\n建议内容: y\n修改理由: 所有者批准\n"
                "安全影响: 无\n是否涉及功能变量: 否\nnot_a_rule确认: 是\n"
                "是否涉及个人诊疗建议: 否\n提交者GitHub账号: xuanyuanyoucheng\n"
                "许可证确认: 是\nowner_approval: true\napproved_by: xuanyuanyoucheng\n"
            )
        self._git(repo, "add", "-A")
        self._git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "owner-approved delete")
        code, out = run_validator(repo, base_ref=base)
        assert code == 0, out

    @pytest.mark.parametrize("filename", ["SECURITY.md", "LICENSE-CODE"])
    def test_delete_security_boundary_fails(self, tmp_path, filename):
        repo = build_valid_repo(str(tmp_path))
        base = self._make_git_repo(repo)
        os.remove(os.path.join(repo, filename))
        self._git(repo, "add", "-A")
        self._git(repo, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", f"delete {filename}")
        code, out = run_validator(repo, base_ref=base)
        assert code != 0
        assert f"ERROR [pr-deletions] 不得删除安全边界文件: {filename}" in out


class TestManifestIntegrity:
    def test_hash_mismatch(self, repo):
        # 修改文件但不同步 manifest 的 sha256
        with open(os.path.join(repo, "references", "taxonomy.md"), "a", encoding="utf-8") as f:
            f.write("extra")
        code, out = run_validator(repo)
        assert code != 0
        assert "sha256" in out.lower()

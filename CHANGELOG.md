# 变更记录（Changelog）

本文件记录「轩辕有承·中医误治警示学习助手」公开仓库的版本发布与社区修改。

## V2.1（当前公开版本）

- 初始公开基线：
  - 2709 个公共学习单元（1219 张误治医案警示卡 + 814 张医论辨误卡 + 341 张证据卡 + 335 张合辑总览卡）；
  - 建立公开文件清单与 SHA256（`RELEASE_MANIFEST.json`、`public-manifest.json`）；
  - 保留 CC BY-NC-SA 4.0 许可证。
- 建立社区治理体系：
  - 新增 `CONTRIBUTING.md`、`CONTRIBUTING.en.md`、`GOVERNANCE.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`、`CODEOWNERS`、`OWNER_REVIEW_GUIDE.md`；
  - 新增内容修订提案制度（`community/proposals/`）；
  - 新增 PR 模板与 Issue 模板（`.github/`）；
  - 新增离线公共仓库验证器（`tools/validate_public_skill.py`）与自动测试（`tests/`）；
  - 新增 Pull Request 自动检查工作流 `validate-public-skill`（只读权限、不使用 secret、不调用外部 API）。

## 以后

社区修改合并后将在此处追加条目，格式如下：

```
## V2.x（发布日期）

- 变更摘要；
- 涉及的学习单元 public_id 与数量变化（如有）；
- 版本命名与发布由所有者决定。
```

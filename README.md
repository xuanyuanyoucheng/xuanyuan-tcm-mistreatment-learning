# 轩辕有承｜中医误治警示学习助手

**从古代中医误治记录中，提取错误决策、危险信号与功能变量启示。**

本项目是一个面向中医学习、医学史研究与医疗风险识别的公共知识学习项目。通过结构化整理古代误治医案、医论与文献片段，建立可检索、可比较、可持续完善的学习资料体系。

## 一、品牌与项目定位

- **项目名称：** 轩辕有承·中医误治警示学习助手
- **项目类型：** 公共知识库、AI 学习 SKILL、医疗风险研究辅助资料。
- **内容来源：** 古代中医误治医案、误治医论及历史文献片段，结合 AI 辅助整理。
- **内容审核：** DeepSeek Flash 分阶段多轮审核，未经临床同行评审。
- **核心研究方向：** 错误决策链、危险信号、方证辨析、功能变量启示及跨案例比较。

本项目采用统一的五问分析框架：

1. 发生了什么？
2. 哪一步错了？
3. 为什么会错？
4. 哪些危险信号被忽略？
5. 对功能变量有什么启示？

通过统一分析框架，将分散的历史医案转化为具有结构化索引和比较价值的学习资料。

## 二、四类内容结构

### 1. 误治医案警示卡

目录：`references/warning-cases/`

主要包括：
- 古籍原文
- 白话讲述
- 误治关键
- 错误决策链
- 被忽略的危险信号
- 学习要点
- 功能变量启示
- 适用边界与免责声明

### 2. 医论辨误卡

目录：`references/medical-discourses/`

主要包括：
- 医论主题
- 白话解释
- 辨误核心
- 错误决策链
- 被忽略的危险信号
- 学习要点
- 功能变量启示
- 免责声明

### 3. 误治文献证据卡

目录：`references/evidence-fragments/`

主要包括：
- 文献片段
- 白话翻译
- 能够确认的事实
- 无法确认的部分
- 警示价值
- 学习要点
- 功能变量启示
- 完整性限制与免责声明

### 4. 多案合辑总览卡

目录：`references/collections/`

主要包括：
- 合辑原文与白话
- 拆分子项数量
- 子卡标题与链接
- 子卡类型
- 跨案例关联索引

## 三、知识库检索方法

项目提供多维度索引：

| 检索维度 | 文件目录 |
|---|---|
| 按误治方式 | `references/by-error-type/` |
| 按病证分类 | `references/by-disease-category/` |
| 按危险信号 | `references/by-danger-signal/` |
| 按功能变量 | `references/by-functional-variable/` |
| 全量索引 | `references/index.md` |

使用 AI 或其他工具调用本项目时，建议先读取 `SKILL.md`，再根据实际问题读取相关索引和学习卡片。

每次按需读取相关资料，不建议一次性加载全部知识库。

## 四、功能变量研究说明

功能变量是本项目用于分析和归纳历史案例的探索性研究方向。

相关内容主要用于：
- 观察不同案例之间的共同特征。
- 分析条件、状态与结果之间的关系。
- 归纳可能存在的变化规律。
- 为后续研究提供可检验的假设。

所有功能变量启示均使用 `not_a_rule` 标记。

这些内容属于待验证假设，未经临床验证，不构成医学规则，不得直接作为临床诊疗依据。

## 五、适用人群

- 中医学习者及研究者
- 医学史研究爱好者
- 中医药科普教育工作者
- 医疗风险识别与分析研究人员
- AI 知识库、医学知识工程及智能体开发者

## 六、免责声明

本项目内容由 AI 辅助整理，经 DeepSeek Flash 分阶段多轮审核，未经临床同行评审。

本知识库仅用于历史资料学习、知识研究和医疗风险警示，不构成诊断、处方、剂量或治疗建议。

请勿根据历史医案直接模仿古方用药。

古代医学文献的历史记载不等于现代医学证据。功能变量启示属于待验证假设，不得升级为确定的临床安全规则。

## 七、许可证与版权说明

本项目采用知识内容与软件代码分离的双许可证制度。

### 1. 知识内容：CC BY 4.0

本仓库中由项目维护者原创或有权授权的知识整理、注释、分类、说明文档及 SKILL 内容，采用：

**Creative Commons Attribution 4.0 International（CC BY 4.0）**

允许在遵守许可证条件的前提下：
- 复制和再分发。
- 修改、改编和二次创作。
- 用于商业和非商业用途。
- 整合到其他知识库、研究项目及 AI 应用。

使用者必须按照许可证要求注明原作者和来源，提供许可证链接，并在修改时说明所作修改。

项目许可说明见 [LICENSE](LICENSE)，完整条款见 [CC BY 4.0 官方法律文本](https://creativecommons.org/licenses/by/4.0/legalcode)。

### 2. 软件代码：MIT

本仓库中由项目维护者有权授权的软件源代码、脚本、测试代码及软件工具，采用 MIT License。

允许使用、复制、修改、合并、发布、分发、再许可及商业使用，但必须保留原版权声明和许可证声明。

许可证全文及说明：[LICENSE-CODE](LICENSE-CODE)

### 3. 第三方及古籍材料

古籍原文、引用材料及第三方作品的权利状态，按照各自来源和适用法律确定。

本项目许可证不改变第三方材料原有的权利状态，也不主张对公有领域材料或第三方作品享有独占版权。

**注意：CC BY 4.0 适用于知识内容，MIT 适用于软件代码，两者的授权范围不得混淆。**

## 八、参与项目

欢迎对知识整理、错误决策链分析、危险信号识别、索引结构及软件工具提出改进建议。

- [中文贡献指南](CONTRIBUTING.md)
- [English Contribution Guide](CONTRIBUTING.en.md)
- [项目治理规则](GOVERNANCE.md)
- [安全政策](SECURITY.md)
- [版本与文件清单](RELEASE_MANIFEST.json)

项目坚持知识开放、来源透明、结构化研究和医疗安全优先的原则。

---

# Xuanyuan Youcheng | TCM Mistreatment Learning Assistant

A structured public knowledge project for studying historical Chinese medicine mistreatment records, identifying erroneous decision chains, recognizing warning signs, and exploring functional-variable hypotheses.

## Project Overview

The repository organizes historical Chinese medicine case records, medical discussions, and documentary evidence into searchable learning materials.

Its analytical framework uses five questions:

1. What happened?
2. Which decision went wrong?
3. Why did the error occur?
4. Which warning signs were overlooked?
5. What functional-variable hypotheses can be explored?

## Content Categories

1. Mistreatment Case Warning Cards
2. Medical Discourse Analysis Cards
3. Documentary Evidence Cards
4. Multi-Case Collection Overviews

See the `references/` directory for the complete knowledge base and indexes.

## Intended Audience

- Chinese medicine students and researchers
- Medical history researchers
- Healthcare risk education practitioners
- Medical knowledge engineering developers
- AI knowledge-base and agent developers

## Disclaimer

This repository is intended for historical study, educational research, and healthcare risk awareness only.

Its content is AI-assisted and has not undergone clinical peer review. It does not constitute medical diagnosis, prescriptions, dosage instructions, or treatment recommendations.

Functional-variable insights are exploratory hypotheses marked `not_a_rule`. They are not established medical rules or clinically validated treatment principles.

## Licensing

This repository uses separate licenses for the knowledge materials and software that the project maintainer has the right to license:

- **Knowledge materials:** Creative Commons Attribution 4.0 International ([LICENSE](LICENSE)).
- **Software source code, scripts, tests, and tools:** MIT License ([LICENSE-CODE](LICENSE-CODE)).

Third-party works and historical source materials remain subject to their respective rights and licenses.

CC BY 4.0 requires appropriate attribution, a license link, and an indication of modifications. Commercial reuse is permitted subject to the license terms.

---

**Project:** Xuanyuan Youcheng  
**Repository:** https://github.com/xuanyuanyoucheng/xuanyuan-tcm-mistreatment-learning

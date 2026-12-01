# Contributing Guide (English)

Welcome to **Xuanyuan TCM Mistreatment Warning Learning Assistant**. This repository is open to contributions from **TCM enthusiasts who do not know Git** and **AI users**. This guide explains, in simple terms, how to contribute safely.

> One rule first: **do not directly rewrite other people's cards and commit them.** Learning units have strict acceptance rules. Please follow the steps below.

---

## 1. Key principles

- This is a **public learning repository** publishing curated historical mistreatment cases, medical discourses and literature fragments. It is **not medical advice**.
- By contributing, you agree to release the portions you are authorized to license under the applicable [license](#8-license).
- The repository owner **轩辕有承** (GitHub account `xuanyuanyoucheng`) keeps the **final editorial and merge decision**. A pull request does not mean automatic acceptance.
- Every Pull Request (PR) automatically runs the security check **`validate-public-skill`**. PRs that fail are not merged.

## 2. What you may contribute

- Within the **learning unit cards** (2709 public learning units):
  - plain-language passages that are unclear or hard to read;
  - obvious typos or punctuation errors;
  - inaccurate categorization (error type / disease category / danger signal / functional variable);
  - missed danger signals, or inaccurate error-decision chains;
  - poorly worded learning points or functional-variable insights.
- Improvements to the **SKILL usage, index, retrieval and answer rules**.

## 3. What must use a Content Revision Proposal (not direct edits)

Changes that **modify, delete or merge any of the existing 2709 public learning units** must **first** create a Content Revision Proposal, then open a PR:

1. Copy `community/proposals/TEMPLATE.md` to `community/proposals/<proposal_id>.md`;
2. Fill in all required fields (see template);
3. **Deleting or merging** any public learning unit additionally requires explicit owner approval (`owner_approval: true` and `approved_by: xuanyuanyoucheng`), otherwise the validator blocks it.

> This protects historical learning content from arbitrary changes. **Adding** a brand-new card is not covered by this rule, but still must follow the format and safety rules in this guide.

## 4. Step-by-step contribution (zero-Git version)

### Step 1: Fork (copy the repo to your account)

1. Open: https://github.com/xuanyuanyoucheng/xuanyuan-tcm-mistreatment-learning
2. Click the **Fork** button in the top-right corner.
3. GitHub copies the repository to your account: `https://github.com/your-username/xuanyuan-tcm-mistreatment-learning`.

### Step 2: Create a branch (a new line of work in your fork)

1. Open **your forked repository**.
2. Click the **Branch** dropdown, type a new name such as `fix-typo-01`, and click **Create branch: fix-typo-01**.
3. All your changes will be made on this branch, leaving the main branch untouched.

### Step 3: Edit a file (directly on the GitHub web page)

1. On the branch, open the file you want to change (e.g., `references/warning-cases/MJ-xxxx.md`).
2. Click the pencil icon (✏️ **Edit this file**) next to the file title.
3. Make your edit. **Follow the safety rules in Section 6.**
4. Under "Commit changes", write a short description, choose **Create a new branch...** or confirm the current branch, then click **Commit changes**.

### Step 4: Open a Pull Request

1. Return to your fork's home page. GitHub usually shows a banner: **"This branch is N commits ahead"**, with a **Compare & pull request** button. Click it.
2. Confirm `base repository` is `xuanyuanyoucheng/xuanyuan-tcm-mistreatment-learning`, `base` is `main`; `head repository` is your fork, `compare` is your branch.
3. Fill in the PR template and tick all the promise boxes.
4. Click **Create pull request**.

After that:
- the automatic check (`validate-public-skill`) runs;
- if any box or check shows red ✗, fix the issue (Step 3) and push again;
- the owner reviews and merges; if rejected, the reason is given in the comments.

## 5. How to fill in public_id

The `public_id` is the **main part of the card file name** (without the `.md` extension).

- For `references/warning-cases/MJ-002003ed9728643b.md`, public_id is `MJ-002003ed9728643b`.
- For `references/evidence-fragments/MJ-xxxx__s1_abc123.md`, public_id is `MJ-xxxx__s1_abc123`.

Put the card's public_id in the PR description and in the proposal's `target_public_id` so reviewers can locate it quickly.

## 6. Safety rules (violations are automatically blocked)

The following are **prohibited**:

1. **No personal medical records, patient privacy or anyone's health information.** This repository only contains historical ancient-text content.
2. **No personal diagnosis, prescription or dosage advice.** Do not write "you should take …", "your condition is …", "take X grams once …".
3. **New functional-variable content must be marked `not_a_rule`** and noted as "not clinically validated"; never present an unverified hypothesis as a definitive clinical rule.
4. **No private absolute paths** (e.g., `C:\Users\your-name\...`, `/Users/xxx/...`).
5. **No internal data**: do not include `state`, `store`, `registry`, ledgers, API keys, or real secrets.
6. **Do not re-leak bibliographic source fields**: do not add structured lines such as "出处：…" or "来源：…".
7. **Do not remove disclaimers.** Every card must keep the fixed medical disclaimer.
8. **Do not delete or bypass `SKILL.md`, security files, the validator script or workflows.**
9. **Do not reduce the existing 2709 public learning units**, unless covered by an owner-approved change marker.
10. **Do not break Markdown links**, do not submit empty files, and do not leave TODO/TBD placeholders.

## 7. What may be edited directly (no proposal needed)

- Fixing typos, punctuation, or obvious plain-language wording (without changing meaning);
- fixing broken links in navigation/index files;
- improving the wording of README, this guide, or the code of conduct;
- suggesting new functional-variable or danger-signal categories (best via a proposal).

> Criterion: **does it change the facts or medical meaning of historical content?** If it only changes "wording" not "content", direct edit is fine; once content is added/removed/modified, propose first.

## 8. License

- **Knowledge materials** use [CC BY 4.0](LICENSE).
- **Software source code, scripts, tests, and tools** use [MIT](LICENSE-CODE).

By contributing, you agree to release the portions you are authorized to license under the applicable license. For mixed contributions, apply the corresponding license to each part. Historical source texts and third-party materials retain their respective rights and licenses. If you quote or include these materials, identify the source and the applicable license or basis for use.

## 9. Getting help

- Look in `community/proposals/` for related discussions;
- open an Issue describing your problem;
- for security-related private issues, **do not post publicly**; report per `SECURITY.md`.

---

Thank you for contributing. Every careful contribution helps more people learn from historical mistreatment.

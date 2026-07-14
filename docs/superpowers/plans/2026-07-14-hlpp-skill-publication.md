# HLPP-SKILL Publication Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish `wcx12/HLPP-SKILL` as a public, multi-skill GitHub repository containing the validated Top-Down business communication skill with explicit attribution to 钰渟姐.

**Architecture:** Keep each reusable Codex skill under `skills/<skill-name>/`. Use the repository README as the discovery, installation, and usage entry point; preserve skill-specific UI metadata inside each skill folder.

**Tech Stack:** Markdown, YAML, Git, GitHub CLI, Codex skill validation scripts

---

### Task 1: Establish the publication baseline

**Files:**
- Verify absent: `README.md`
- Verify absent: `LICENSE`
- Verify absent: `skills/structuring-top-down-communication/SKILL.md`

- [ ] **Step 1: Run the pre-publication assertion**

Run a PowerShell assertion that requires the README, license, published skill, attribution, installation instructions, and invocation example.

Expected: FAIL because the publication files do not exist yet.

### Task 2: Publish the Top-Down skill

**Files:**
- Create: `skills/structuring-top-down-communication/SKILL.md`
- Create: `skills/structuring-top-down-communication/agents/openai.yaml`

- [ ] **Step 1: Copy the validated local skill**

Copy both source files from `C:\Users\10627\.codex\skills\structuring-top-down-communication` while preserving UTF-8 encoding.

- [ ] **Step 2: Add attribution**

Append this section to the published `SKILL.md` only:

```markdown
## 经验来源与致谢

Top-Down 业务表达 SKILL 的核心方法框架源自钰渟姐在业务汇报与信息同步中的实践经验，经结构化整理后形成可复用的 Codex 技能。
```

- [ ] **Step 3: Validate the copied skill**

Run:

```powershell
$env:PYTHONUTF8='1'
python C:\Users\10627\.codex\skills\.system\skill-creator\scripts\quick_validate.py C:\Users\10627\Documents\HLPP-SKILL\skills\structuring-top-down-communication
```

Expected: `Skill is valid!`

- [ ] **Step 4: Commit the published skill**

```powershell
git add skills/structuring-top-down-communication
git commit -m "Add Top-Down communication skill"
```

### Task 3: Create repository documentation and license

**Files:**
- Create: `README.md`
- Create: `LICENSE`

- [ ] **Step 1: Write README**

Include the repository purpose, extensible folder convention, available-skills table, attribution, `$skill-installer` GitHub URL, manual installation steps for Windows/macOS/Linux, explicit invocation, example prompts, behavior notes, and contribution guidance.

- [ ] **Step 2: Add MIT License**

Use the standard MIT License with copyright year `2026` and holder `wcx12`.

- [ ] **Step 3: Run repository assertions**

Verify:

- README includes `钰渟姐`.
- README includes `$skill-installer` and `$structuring-top-down-communication`.
- README links to `skills/structuring-top-down-communication`.
- Skill folder name equals the YAML frontmatter name.
- `agents/openai.yaml` references the correct skill identifier.
- No credential patterns or unintended absolute local paths appear in published README, LICENSE, or skill files.

Expected: all assertions pass.

- [ ] **Step 4: Commit documentation**

```powershell
git add README.md LICENSE docs/superpowers/plans/2026-07-14-hlpp-skill-publication.md
git commit -m "Document installation and usage"
```

### Task 4: Publish and verify the GitHub repository

**Files:**
- No new local files

- [ ] **Step 1: Review publication scope**

Run `git status -sb`, `git log --oneline`, and inspect the complete tracked file list. Confirm there are no unrelated files.

- [ ] **Step 2: Create and push the public repository**

Run:

```powershell
gh repo create HLPP-SKILL --public --source . --remote origin --push --description "Reusable Codex skills from practical experience"
```

Expected: public repository `https://github.com/wcx12/HLPP-SKILL` with `main` pushed.

- [ ] **Step 3: Verify the remote**

Run `git remote -v`, `git status -sb`, `gh repo view wcx12/HLPP-SKILL`, and inspect the remote file tree through GitHub.

Expected: local `main` tracks `origin/main`, the repository is public, and README plus skill files are visible remotely.

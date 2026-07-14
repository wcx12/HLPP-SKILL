# HLPP-SKILL Repository Design

## Objective

Create a public GitHub repository at `wcx12/HLPP-SKILL` that can host multiple reusable Codex skills. Publish the existing `structuring-top-down-communication` skill as the first entry and document installation and usage clearly.

## Repository Structure

```text
HLPP-SKILL/
├── README.md
├── LICENSE
├── docs/
│   └── superpowers/specs/
│       └── 2026-07-14-hlpp-skill-repository-design.md
└── skills/
    └── structuring-top-down-communication/
        ├── SKILL.md
        └── agents/
            └── openai.yaml
```

The `skills/` directory is the stable extension point. Each skill owns one folder named after its frontmatter `name`, so future skills can be added without changing the installation model.

## Published Skill

Copy the validated local skill from `C:\Users\10627\.codex\skills\structuring-top-down-communication` without changing its behavioral rules. Add an attribution section to the published `SKILL.md` stating that its core method originates from 钰渟姐's experience in business reporting and information synchronization.

Use this attribution in both the skill and the repository README:

> Top-Down 业务表达 SKILL 的核心方法框架源自钰渟姐在业务汇报与信息同步中的实践经验，经结构化整理后形成可复用的 Codex 技能。

## README Content

The root README will include:

1. Repository purpose and directory convention.
2. An available-skills table with the Top-Down skill.
3. The attribution statement.
4. Installation through `$skill-installer` using the GitHub skill-folder URL.
5. Manual installation into `$CODEX_HOME/skills` or `~/.codex/skills`.
6. Explicit invocation and example prompts using `$structuring-top-down-communication`.
7. Scope, missing-data behavior, and contribution guidance.

## Licensing and Visibility

Create the GitHub repository as public. Apply the MIT License so others can copy, modify, and redistribute the repository while preserving the license notice.

## Validation and Publication

Before publication:

- Run the official Codex skill validator on the copied skill.
- Verify the frontmatter name matches the folder name.
- Verify `agents/openai.yaml` invokes the correct skill identifier.
- Verify README contains installation, invocation, and attribution sections.
- Check for local absolute paths, secrets, unfinished placeholders, or unintended files.

Commit the repository intentionally, create `wcx12/HLPP-SKILL`, add it as `origin`, and push the `main` branch. Confirm the remote URL and remote file tree after pushing.

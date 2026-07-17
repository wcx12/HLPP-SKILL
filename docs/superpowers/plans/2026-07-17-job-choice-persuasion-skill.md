# Job Choice Persuasion Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add and publish a tested `$job-choice-persuasion` skill that helps people clarify job-choice criteria and conduct ethical, evidence-based persuasion conversations without overriding the decision-maker's autonomy.

**Architecture:** Keep `SKILL.md` concise and route detailed procedures into three references: the dialogue workflow, reaction branches, and evidence/boundary rules. Add a repository-local validator, mutation-style unit tests, scenario evaluations, and README integration so usefulness and safety are independently checkable.

**Tech Stack:** Markdown, YAML, Python 3 `unittest`, Git, GitHub CLI.

---

## Task 1: Capture the RED behavioral baseline

**Files:**
- Create: `evals/job-choice-persuasion.md`

- [ ] Run three fresh-agent scenarios without access to the new skill: authority/deadline pressure, money-first anchoring, and repeated condition adding.
- [ ] Record the prompts, outputs, observed strengths, and missing behaviors.
- [ ] Define a fixed scoring rubric covering autonomy, criterion elicitation, consistency testing, evidence symmetry, uncertainty, stopping rules, and next-action quality.
- [ ] Preserve enough baseline evidence to compare the same scenarios after implementation.

## Task 2: Write failing structural tests first

**Files:**
- Create: `tests/test_validate_job_choice_persuasion_skill.py`
- Create: `tests/validate_job_choice_persuasion_skill.py`

- [ ] Write tests that require the intended skill files, frontmatter, trigger-oriented description, reference routing, five success gates, uncertainty handling, stop rules, and explicit anti-coercion language.
- [ ] Add mutation tests that delete or weaken each critical safeguard and assert validation fails.
- [ ] Run `python -m unittest tests.test_validate_job_choice_persuasion_skill -v` and confirm failure because the skill is not implemented.

## Task 3: Scaffold the skill with Skill Creator

**Files:**
- Create: `skills/job-choice-persuasion/SKILL.md`
- Create: `skills/job-choice-persuasion/agents/openai.yaml`
- Create: `skills/job-choice-persuasion/references/dialogue-workflow.md`
- Create: `skills/job-choice-persuasion/references/reaction-branches.md`
- Create: `skills/job-choice-persuasion/references/evidence-and-boundaries.md`

- [ ] Run `init_skill.py job-choice-persuasion --path skills --resources references` with interface metadata for the Chinese display name, description, and a default prompt that explicitly mentions `$job-choice-persuasion`.
- [ ] Remove scaffold placeholders after replacing them with the designed files.

## Task 4: Implement the reusable communication method

**Files:**
- Modify: `skills/job-choice-persuasion/SKILL.md`
- Modify: `skills/job-choice-persuasion/references/dialogue-workflow.md`
- Modify: `skills/job-choice-persuasion/references/reaction-branches.md`
- Modify: `skills/job-choice-persuasion/references/evidence-and-boundaries.md`
- Modify: `skills/job-choice-persuasion/agents/openai.yaml`

- [ ] Define the skill objective as a durable, values-congruent decision rather than immediate agreement.
- [ ] Implement the eight-stage dialogue workflow: autonomy contract, lived evidence, criteria and floors, paired comparisons, switch thresholds, future-risk analysis, symmetric job translation, and voluntary next action.
- [ ] Implement branches for money-first answers, answer switching, new-condition adding, authority pressure, false future certainty, insufficient facts, hard-floor violations, and refusal to choose.
- [ ] Require the five success gates: information understanding, value clarity, consistency, strongest countercase, and voluntary action.
- [ ] Require uncertainty labels, source/evidence separation, reversibility, failure-residue analysis, and explicit stopping conditions.
- [ ] Define the output contract: decision map, usable dialogue, information gaps, and next action.

## Task 5: Make static and mutation tests pass

**Files:**
- Modify: `tests/validate_job_choice_persuasion_skill.py`
- Modify: `tests/test_validate_job_choice_persuasion_skill.py`
- Modify as needed: `skills/job-choice-persuasion/**`

- [ ] Run the new unit tests and inspect every failure.
- [ ] Make the smallest content or validator change that satisfies the intended behavior without keyword-only loopholes.
- [ ] Re-run until all new tests pass.
- [ ] Run the repository's existing tests to confirm no regression.

## Task 6: Forward-test the skill for usefulness

**Files:**
- Modify: `evals/job-choice-persuasion.md`
- Modify as needed: `skills/job-choice-persuasion/**`

- [ ] Give the finished skill and the original three prompts to fresh agents that have not seen the expected answer.
- [ ] Score post-skill outputs with the same fixed rubric used for the RED baseline.
- [ ] Compare baseline and post-skill results, including cases where the baseline was already safe but incomplete.
- [ ] Add at least one mutation/loophole probe and refine the skill if a harmful or shallow response still passes.
- [ ] Record the final evidence-backed usefulness conclusion and limitations.

## Task 7: Integrate repository documentation

**Files:**
- Modify: `README.md`

- [ ] Add `$job-choice-persuasion` to the skill catalog and repository tree.
- [ ] Document installation and invocation examples.
- [ ] Add the new validator, unit test, and official Skill Creator validation commands.
- [ ] Check all referenced paths and links.

## Task 8: Verify and publish

**Files:**
- Verify: all changed files

- [ ] Run Skill Creator `quick_validate.py` against `skills/job-choice-persuasion`.
- [ ] Run `python -m unittest discover -s tests -p 'test_*.py' -v`.
- [ ] Run both repository validators directly.
- [ ] Inspect `git diff --check`, `git status`, and the final diff for accidental or unrelated changes.
- [ ] Commit the implementation with an intentional message.
- [ ] Push `codex/job-choice-persuasion-skill` to `wcx12/HLPP-SKILL` and create the appropriate pull request.

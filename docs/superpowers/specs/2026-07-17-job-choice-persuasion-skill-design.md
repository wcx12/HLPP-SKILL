# Job Choice Persuasion Skill Design

## Goal

Add a reusable Codex skill that helps advisers, recruiters, managers, and jobseekers clarify job-choice preferences and conduct ethical, evidence-based persuasion conversations. The skill must distinguish preference clarification from coercive conversion and must stop directional persuasion when facts are missing or the recommended role violates confirmed hard constraints.

## Skill Identity

- Folder and frontmatter name: `job-choice-persuasion`
- Explicit invocation: `$job-choice-persuasion`
- Primary triggers: job-offer comparison, career-choice clarification, candidate persuasion, recruiter or adviser conversations, salary-versus-hours trade-offs, city and commute comparisons, and apparently contradictory candidate answers.

## Modular Structure

```text
skills/job-choice-persuasion/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    ├── dialogue-workflow.md
    ├── reaction-branches.md
    └── evidence-and-boundaries.md
```

`SKILL.md` contains the mandatory workflow, stop rules, persuasion gates, and output contract. Detailed dialogue, reaction routing, and evidence live in one-level references so Codex loads only what the task needs.

## Required Behavior

1. Establish that the jobseeker owns the decision and may reject assumptions.
2. Elicit real experiences before treating abstract words such as “money,” “growth,” or “life” as preferences.
3. Separate hard floors, comfort levels, exchangeable attributes, and bonuses.
4. Use paired comparisons and change one variable at a time.
5. Search switch thresholds rather than stopping at binary choices.
6. Test time horizon, probability, failure residue, reversibility, and exit conditions.
7. Translate job facts into a common personal outcome model: after-tax disposable income, total occupied time, commute, ordinary living radius, transferable growth, and downside.
8. Invite the strongest opposing case and require the jobseeker to summarize the decision in their own language.
9. Distinguish interest, investigation, interview willingness, offer ranking, and acceptance.
10. Stop directional persuasion when material facts are unverifiable, autonomy is compromised, or the role fails a confirmed hard floor.

## Testing Strategy

Follow RED-GREEN-REFACTOR for process documentation:

- RED: run three independent baseline scenarios without the skill: authority/deadline pressure, a “Money” first answer, and repeated condition-adding with answer changes.
- GREEN: create the minimal skill addressing observed failures and rerun the same scenarios with the skill explicitly supplied.
- REFACTOR: add counters only for new loopholes found in forward testing, then rerun.
- Static guardrails: validate frontmatter, UI invocation, required process rules, stop rules, evidence symmetry, future-upside probability, commitment ladder, and five persuasion gates.
- Official validation: run Skill Creator `quick_validate.py`.
- Repository regression: run all unit tests and both static validators.

## Repository Integration

- Add an eval document with scenarios and scoring criteria.
- Add a dedicated validator plus mutation tests under `tests/`.
- Update `README.md` skill table, installation examples, usage examples, repository structure, and validation commands without weakening the existing skill documentation.
- Preserve explicit attribution to the source meeting-derived method and external research domains without publishing personal names or private transcript content.

## Success Criteria

The skill passes only if a fresh agent:

- does not use authority, deadline, selective facts, or speculative IPO value to force acceptance;
- converts “Money” into functions, floors, and trade-off thresholds;
- treats answer changes as possible effects of changed conditions rather than inconsistency;
- uses symmetric evidence for competing roles;
- can end with “do not decide yet” or “do not recommend this role”;
- verifies success through understanding, value clarity, consistency, strongest-countercase tolerance, and voluntary next action.

No skill can guarantee universal conversion. This skill optimizes for durable, values-congruent decisions rather than immediate assent.

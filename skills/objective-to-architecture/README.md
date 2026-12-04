# Objective to architecture — portable skill (v3)

Copy this whole directory into your agent's workspace skill directory (for example `.agents/skills/objective-to-architecture/`), or install it in your harness's supported global skills location. Discovery and native subagent support vary; explicitly reference SKILL.md if needed. Python 3.10+ is required for the bundled standard-library tooling. No broker dependencies or remote services are installed by this skill.

## Start a new project

Minimum input: `IDEA.md` (or `idea.md`), plus any authoritative requirements and constraints. Give the agent: “Run objective-to-architecture for this project. Derive/validate objectives from my sources, initialize missing planning files, research and integrate every eligible objective, independently review and checkpoint. Stop before implementation.” See `references/project-setup.md`.

The skill creates the planning config, registry (agent-derived), plan, architecture, ledger, glossary, and evidence workspace without replacing existing work. Custom review gates come from the project's configuration and domain profile, not the reusable skill. Add `.planning/` to the project's Git ignore rules. The skill's scripts work without the Ziridium repository wrappers:

```
python3 PATH_TO_SKILL/scripts/planning_validator.py --root PROJECT
python3 PATH_TO_SKILL/scripts/planning_checkpoint.py --root PROJECT recover
python3 PATH_TO_SKILL/scripts/planning_checkpoint.py --root PROJECT publish --stage STAGE_DIR
python3 -m unittest discover -s PATH_TO_SKILL/scripts -p 'test_planning.py' -v
```

Do not edit accepted evidence directly. Use staged publication; retain history. If migrating existing approvals from schema v1, obtain fresh independent review instead of retroactively approving with hashes. See project setup.

## Limits

Structural validation binds exact reviewed bytes and records distinct declared agent references; it cannot prove source truth, actual dispatch independence, omitted dependencies or malicious forgery. It is not an execution scheduler. Pilot native execution in your harness before relying on an unattended run. Journal locking serializes cooperating writers; unrelated external changes can require manual reconciliation.

# Project setup

## Inputs

Use `IDEA.md` or `idea.md` as the minimum input; read any official problem statement, constraints, reference environments, previous decisions and repository instructions. Recover existing facts before asking. If the idea is missing, stop. Distinguish externally mandated requirements, user-selected decisions, inferred needs and optional scope. Record material gaps instead of inventing facts.

Create or preserve `OBJECTIVES.md`: one Markdown table row per stable `OBJ-01`, `OBJ-02`, ... ID (any count, gaps allowed). Give each row a title, required observable behavior, source requirement references and acceptance condition; related links are not hard prerequisites. Derive a draft from the idea if absent; confirm ambiguous or material requirements with the user before approval. Preserve existing IDs. Identify the project's requirement IDs (any stable nonempty strings) and map them in the registry. If there are no separate requirement IDs, derive them from the idea; an empty requirement list means no separately enumerated requirements, not permission to omit objective coverage.

Create `PLANNING_CONFIG.json` (schema_version 2) with `project`, `review_inputs` (nonempty list of repo-relative UTF-8 Markdown/JSON/text source indexes or requirements), `requirement_ids` (unique strings), `domain_gates` (additional snake_case gates). Core gates are requirements, coherence, acceptance_tests, resource_fit, research_license. Add a project-specific review profile in `docs/planning/DOMAIN_PROFILE.md` when needed; include it in review_inputs. Record exact criteria for each additional gate. Source originals/binary hashes are recorded in preflight, not blindly decoded as text. No fixed domain, objective count, evaluation harness or requirement numbering in this skill.

Example: `{"schema_version":2,"project":"Document organizer","review_inputs":["IDEA.md","docs/planning/DOMAIN_PROFILE.md"],"requirement_ids":["NEED-A"],"domain_gates":["privacy"]}`.

## Initialize

Use the skill's bundled `scripts/init_planning.py --root PROJECT --project NAME` after creating the registry. Optional repeated `--input PATH`, `--requirement ID`, `--domain-gate NAME`; an existing config is preserved. The script creates missing PLAN.md, ARCHITECTURE.md, PROGRESS.md, GLOSSARY.md and research/decisions/issues directories, without overwriting existing content. For a project without AGENTS.md, write concise project-specific authority and source pointers; do not overwrite existing instructions. Validate using `scripts/planning_validator.py --root PROJECT` (paths relative to skill directory). Preserve existing state. Schema v1 approvals cannot be upgraded by generating hashes after the fact: archive evidence, reopen with NEEDS_REVIEW and obtain fresh review; reconcile safely before running. Do not manufacture previous approvals.

**Done:** registry and ledger match; config and source pointers exist; initial validator passes or reconciliation gaps are reported. Begin preflight. The agent derives requirements/objectives; the initializer does not use AI or invent them.

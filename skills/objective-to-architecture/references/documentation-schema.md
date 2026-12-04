# Documentation schema (version 2)

One evidence trail per objective; do not duplicate reports in canonical summaries. IDs from OBJECTIVES.md; any number of rows, stable `OBJ-` plus at least two digits. Use `research/OBJ-XX/attempt-NNN/` (NNN cumulative unique integer, zero-padded to at least 3 digits). Every reserved attempt has nonempty requirements.md; reserve it with the ledger, including blocked-by-prerequisite attempts. Reports may be supplemented while active. Retain failed attempts.

| File in attempt | Template |
|---|---|
| requirements.md | [requirements](../templates/requirements.md) |
| research-01.md … research-03.md | [research](../templates/research-report.md) |
| synthesis.md | [synthesis](../templates/synthesis.md) |
| architecture-delta.md | [delta](../templates/architecture-delta.md) |
| review.md | [review](../templates/review.md) |
| gate.json | [approval manifest](../templates/gate.json) (PASS only) |
| blocker.md / block.json | [blocker](../templates/blocker.md) / [block manifest](../templates/block.json) |

Global source evidence `research/PREFLIGHT.md` ([template](../templates/preflight.md)). Canonical PLAN.md and ARCHITECTURE.md contain exactly one active H2 `## OBJ-XX — Title` per approved objective, with [plan template](../templates/plan-section.md) and accepted architecture delta/reference respectively. Section boundaries are H2 headings outside fenced code. Section bytes retain line endings/content, ignore separator trailing CR/LF and append one LF (`planning_validator.sections`). Hash exact accepted candidate sections; append unrelated sections without modifying previous bodies. Preserve glossary as vocabulary only. Immutable accepted decision path `decisions/ADR-OBJ-XX-rN.md`, [ADR template](../templates/adr.md); N increases on every new accepted revision. Do not fabricate elaborate ADRs for routine choices. Preserve historical seeds and records.

Ledger PROGRESS.md columns `ID | Status | Attempts | Revision | ADR | Gate | Reason / next action`. Exactly registry order. Initial PENDING/PENDING_REVIEW has zero attempts. IN_PROGRESS/NEEDS_REVIEW/APPROVED/BLOCKED require reserved attempt; contiguous attempt directories with requirements. APPROVED has positive active revision, ADR path and current attempt gate.json. BLOCKED has revision/ADR `—`, current attempt block.json in Gate, and `reason; owner: ...; next: ...` matching manifest. Other statuses use `—` for active revision/ADR/Gate. Reopened approvals retain prior evidence, clear active links/remove active headings and become NEEDS_REVIEW. Unresolved global blockers may use `| BLOCK-01 | Scope | Severity | ... |`; severity Informational, Resolved or Not applicable is nonblocking, with source justification. Status from execution protocol.

## Approval manifest

Use schema_version 2. `files` maps repo-relative paths to SHA-256 of exact bytes. Mandatory: PLANNING_CONFIG.json, OBJECTIVES.md, every configured review_inputs file, research/PREFLIGHT.md, requirements, all actual researcher reports, synthesis, architecture-delta, review and active ADR. Include other decisive evidence files. `sections` maps PLAN.md and ARCHITECTURE.md to objective section hashes. `dependencies` maps hard objective IDs to active integer revisions. `preflight_facts` lists actual anchors. `authors` is the unique actual author refs parsed from `Author ref:` headers in synthesis/delta/research reports. `independent_reviewer` is the actual distinct reviewer ref. `gates` contains all core plus configured domain gate keys PASS. Review headers must match exact author refs, reviewer, verdict, gate map, dependency map, proposal/delta/ADR hashes, preflight hash, section hashes and full evidence hash map excluding review.md itself. The reviewer checks staged bytes before publication; only then add hash of review.md to manifest. Do not update hashes to bless unreviewed content. Whole preflight/config/registry/input hashes are conservative invalidation; archive snapshots before changes.

## Block manifest

schema_version 2, objective, attempt, verdict BLOCK, reason, owner, next_action, files hashes for requirements.md and nonempty blocker.md plus available supporting evidence. No fabricated reviewer if blocked before dispatch. Ledger reason contains exact values. Historical manifests and closed-attempt artifacts immutable.

## Final evidence

Both terminal states require `research/FINAL_REVIEW.md` and `research/final-gate.json` ([template](../templates/final-gate.json)). `verdict` PASS for READY, BLOCK for COMPLETE_WITH_BLOCKERS; `independent_reviewer` fresh distinct reference. `revisions` map current approved IDs to revisions, `blocked` map blocked IDs to current block.json paths, `global_blockers` ordered unresolved global IDs, `coverage` map every configured requirement ID to COVERED/BLOCKED/GAP (READY only COVERED). `files` binds config, registry, all review inputs, preflight, plan, architecture, terminal PROGRESS.md, glossary if present, all active approval/block manifests and FINAL_REVIEW.md. Final review headers match exact maps and evidence hashes excluding its own file; final manifest hashes review after return. Stage prospective terminal ledger with exact review bytes/manifest. Use checkpoint helper and validate; user approval remains separate.

Validator detects structural inconsistencies, not semantic truth or forged dispatch refs. SHA-256 is an integrity binding, not a signature or malicious-writer protection. Keep evidence in version control only with permission and without secrets.

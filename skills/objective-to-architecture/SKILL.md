---
name: objective-to-architecture
description: Convert a project idea and requirements into a researched, independently reviewed architecture and implementation plan. Use for explicit requests to start or resume objective-based design planning, not coding.
---

# Objective to architecture

Produce one coherent design an implementer can build from. Work the frontier, use fresh-context subagents and publish validated checkpoints. The orchestrator alone publishes canonical state. Project requirements and domain gates come from the project, not this skill.

## 1. Initialize and preflight

Read the project idea, requirements, constraints, existing decisions and `AGENTS.md` if present. Follow [project setup](references/project-setup.md) when inputs or workspace files are missing. Discover actual capabilities, check sources and domain profile, recover any unfinished transaction, and use [preflight](templates/preflight.md). Record source gaps and available tools, not assumed capabilities.

**Done:** valid registry/config/ledger, source-grounded preflight, actual available tools and explicit blockers. No invented requirements or approvals.

## 2. Take the frontier

Follow [execution protocol](references/execution-protocol.md#frontier). Choose the lowest eligible ID in registry order. Inspect requirements, project boundary, prior decisions and accepted dependencies. Reserve an attempt and [requirements brief](templates/requirements.md) together using the checkpoint helper.

**Done:** obligations, source anchors, observable acceptance, dependency revisions, assumptions and reserved decisions are written, or missing evidence is explicit.

## 3. Research

Follow [research protocol](references/research-protocol.md). Dispatch 1–3 fresh independent researchers with focused questions and unique paths. Verify pivotal primary sources and compare baseline and alternatives. Record one [synthesis](templates/synthesis.md).

**Done:** required reports, evidence, licenses/applicability, candidate and remaining tests or blockers exist. No claims of transferred performance.

## 4. Integrate

Dispatch a fresh architect using the [architecture protocol](references/architecture-protocol.md) and [delta template](templates/architecture-delta.md). Integrate one change into the shared system, specifying interfaces, resource limits, failure behavior and public test seams. Prepare exact candidate plan/architecture sections and ADR bytes for review.

**Done:** one coherent candidate, explicit dependencies, affected consumers, constraints, acceptance scenarios and proposed invalidations. Candidate is not yet accepted.

## 5. Review

Dispatch a fresh independent reviewer, not a candidate author. Follow [verification protocol](references/verification-protocol.md). Provide exact candidate bytes/hashes and configured gates. Require evidence and counterexamples, not agreement. Correct within the bounded attempt budget or record a blocker.

**Done:** exact candidate, review and gate verdicts agree; every mandatory gate passes for approval, otherwise revise/block. No reviewer impersonation.

## 6. Checkpoint

Follow [documentation schema](references/documentation-schema.md) and [checkpoint rules](references/execution-protocol.md#checkpoint-and-recovery). Stage proposed canonical changes and actual evidence; publish via `planning_checkpoint.py`. On block, publish requirements and blocker manifest. Invalidate affected approvals before publication. Recompute frontier and continue while budget permits.

**Done:** executable validation passes and transaction is complete, or last valid state is recoverable. Preserve historical evidence. No manual approval shortcuts.

## 7. Finish

When frontier ends, perform a fresh [whole-system review](references/verification-protocol.md#whole-system-review) even with blockers; one bounded repair pass. Publish terminal review and manifest together. If session ends earlier, record DESIGN_INCOMPLETE and resume later. Report actual counts, evidence, test seams and decisions for user approval.

**Done:** terminal evidence validates, or an accurate incomplete checkpoint exists. Stop before implementation or tickets. User approval of design and seams is separate.

The skill is a portable instruction workflow plus local structural tooling, not a scheduler or a proof of independent agent behavior.

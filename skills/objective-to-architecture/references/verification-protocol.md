# Independent verification

Fresh reviewer, not a candidate author. Inspect the exact proposal, canonical section candidates, ADR candidate, source inputs, configured domain profile and research reports. Independently verify sources, challenge with counterexamples and report evidence. The actual run reference must be distinct from researcher, architect and synthesis author references; matching strings alone cannot prove real independence.

## Core gates (every project)

| Gate | Check |
|---|---|
| requirements | All obligations traced to sources; mandatory, inferred and optional scope separated. |
| coherence | Shared interfaces, dependencies, invariant consistency and no silent changes to prior decisions. |
| acceptance_tests | Observable positive/negative/failure tests, independently derived expected results, regression and relevant metrics. |
| resource_fit | Feasible compute, budget, latency, deployment and dependency constraints. Unmeasured evidence is a planned test, not a result. |
| research_license | Decisive source accuracy, baseline, applicability, licensing and artifacts as relevant. |

Add every configured `domain_gates` key and apply its criteria from the project's review profile. All gates must PASS to approve. UNKNOWN mandatory prerequisites cannot pass. REVISE names correctable defects; BLOCK states missing evidence or reserved decision. Use [review template](../templates/review.md) with machine-readable headers, gate verdict map and evidence hashes matching the manifest. Hash exact candidate sections and all reviewed files before review; do not alter reviewed candidate bytes after PASS. The ADR candidate may remain a staged file until publication; use the exact final bytes in review. Review report itself is hashed in gate.json after it is returned. Do not self-award approval.

## Whole-system review

At frontier exhaustion perform a fresh independent final review even if blockers remain. Cover every registry objective and configured requirement ID, system-level architecture/data/control flow, interfaces, dependencies, domain gates, aggregate resource budget, failure modes, deployment, licenses and proposed public test seams. Review the prospective terminal ledger and exact canonical bytes, manifests and inputs. Report PASS only if all objectives approved, all configured requirements covered and no blockers; BLOCK if terminal with unresolved blockers. If repair/pending work remains, leave DESIGN_INCOMPLETE. One bounded global repair pass. Use [final review template](../templates/final-review.md); bind terminal ledger, revision map, blocker map and coverage evidence. No application implementation or test results implied.

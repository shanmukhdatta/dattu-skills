# Architecture integration

Dispatch a fresh architect with the requirements, synthesis, current plan/architecture, glossary, reviewed decisions, domain profile and verified external contracts. Return an incremental [delta](../templates/architecture-delta.md), not an independent replacement system.

Define owners, consumers, versioned input/output contracts, trust/authority and unknown states, side effects, ordering, lifecycle, state, concurrency, error/recovery paths, resource limits and deployment boundaries. Reuse existing capabilities and justify new modules, models or services. Address domain-specific invariants and actual visible inputs; distinguish optional integration from required operational boundaries. Specify what is unobservable or unsupported. Allocate aggregate budgets across components and consider failure propagation.

Test the highest observable public seam: input, expected output/effect, failures and resource targets. Use independent expected outcomes, not implementation-coupled tautologies. Identify impacted interfaces and prior decisions, including transitive consumers. Prepare exact candidate PLAN.md and ARCHITECTURE.md objective sections and proposed ADR text before independent review. Keep proposed bytes out of accepted state until PASS. Only orchestrator publishes.

**Done:** coherent delta, explicit contracts, dependencies, budgets, failure paths, tests and invalidation impact.

# ADR-0001: Modular Monolith First

## Status
Accepted

## Context
The current platform must evolve quickly from a single-tenant internal tool to multi-tenant SaaS. Building microservices immediately would increase delivery complexity and operational risk before domain boundaries are stable.

## Decision
Adopt a modular monolith architecture first, with strict domain modules and service interfaces. Decompose into microservices only after:

1. sustained throughput or latency pressure on bounded contexts
2. independent scaling needs are proven
3. team topology justifies operational split

## Consequences

### Positive
1. Faster delivery and simpler deployments.
2. Easier transactions and consistency in early phases.
3. Lower initial ops burden.

### Negative
1. Requires strict engineering discipline to avoid module leakage.
2. Future extraction work is still required for very high scale.

## Guardrails
1. No direct cross-module model access from view handlers.
2. Domain events for cross-module reactions.
3. API contracts and selectors/services per module.
4. Integration tests for module boundaries.

# ADR-0004: Memory records attempts, not only conclusions

- **Status:** Proposed
- **Date:** 2026-12-12
- **Deciders:** template maintainers (harness engineering)
- **Related:** `memory/README.md`; `.github/skills/retrospective.md`;
  `.github/skills/systematic_debugging.md`; `docs/adr/0000-template.md`

## Context

`memory/learnings.md` held one-fact entries, and its guidance said to delete
entries that turned out to be wrong. That works for a gotcha. It fails for a
problem a team keeps working on: a flaky test, a slow pipeline, a metric that will
not move, a mistake the agent repeats. Each failed try left no trace, so the next
session could try it again, and nothing recorded what a fix was expected to do or
what it actually did.

Yu et al., "Self-Improvement Memory Enables Continual Recursive Self-Improvement"
(arXiv:2611.18856, 2026), studied this gap for systems that improve their own
harness. Their memory groups attempts by root-cause problem. Each attempt records
what changed, what it predicted before evaluation, what it fixed and missed, and the
setting it was measured in. Failed attempts are kept. That full memory beat having
no memory in all ten transfers the paper tested, across benchmarks and models.
Keeping only the problem names gave mixed results.

Building the same memory into a harness lab taught four practical rules:

- **A prediction must be checkable.** It has to be stated against the current
  value, or it predicts nothing. An unguided draft predicted "at most 180 steps"
  against a cap of 10.
- **Record the baseline.** The most useful number was how much the baseline had
  already moved, and it was not being kept.
- **Reading the memory is not enough.** A rule against repeating a failed attempt,
  plus a human review, is what stopped a rejected idea from coming back reworded.
- **One occurrence is not a problem.** A run that misbehaved once did not repeat in
  three more.

## Decision

We will record recurring problems as a **problem with attempts**:

- Each attempt states what changed, `Expected` (written before checking, against
  today's value), what it was compared against, `Observed`, and the context it
  held in.
- A failed attempt is marked `Refuted` and kept. Facts that turn out wrong are
  still corrected.
- A problem is opened the second time it happens, or when a fix that was expected
  to work does not hold.
- `retrospective` and `/retro` record attempts in this form. `systematic_debugging`
  reads a problem's earlier attempts before the first hypothesis, and records a fix
  that did not hold before trying the next one.
- The ADR template gains `Expected outcome` and `Observed outcome`, so a decision
  can be checked against what it promised.

## Expected outcome

Within the next two quarters of a project using this release, a problem that comes
back finds its earlier attempts in `memory/learnings.md`, and no refuted attempt is
tried again without a stated difference. Check it at the first quarterly review by
looking for repeated attempts in the memory.

## Consequences

- Memory entries for recurring problems are longer, and writing `Expected` before
  checking takes discipline. The format is optional for one-off facts.
- `learnings.md` grows, because failed attempts stay. If it outgrows a single read,
  summarize per problem; do not drop attempts.
- `make template-sync` carries only the governed skills. The ADR template and its
  README, `/retro`, `/adr` and `memory/` are project-owned: downstream projects
  copy those changes by hand.
- The change is a practice. It has not been measured as an outcome in this template.

## Observed outcome

Pending.

## Alternatives considered

- **Keep deleting wrong entries.** This loses the failed attempts that stop the
  same idea from being tried twice.
- **Keep a separate attempts file.** It would duplicate `learnings.md`, and agents
  already read that file at the start of work.
- **Record only problem names.** This was the paper's weakest variant, with mixed
  results.

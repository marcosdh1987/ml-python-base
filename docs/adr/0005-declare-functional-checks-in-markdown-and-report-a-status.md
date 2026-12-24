# ADR-0005: Declare functional checks in Markdown and report a status for each

- **Status:** Proposed
- **Date:** 2026-12-24
- **Deciders:** Marcos Soto
- **Related:** [ADR-0002](0002-skills-catalog-v3-metadata-overlays-routing.md),
  [ADR-0003](0003-a-project-carries-a-harness-level-not-the-whole-catalog.md),
  [`functional-verification.md`](../functional-verification.md)

## Context

`verify_changes` ran the quality gate and asked the agent to "exercise the actual
behavior when feasible". A project had nowhere to say what that means, and a skipped
check had no name of its own, so it could be reported as success. The harness also
gave agents no place to learn what the product is for, how its interfaces should
behave, or where its trust boundaries are.

The mechanisms already here cover running things: Make targets, pytest, and an agent
that can execute a command and read its output.

## Decision

1. A project declares its critical scenarios in an optional `docs/VERIFICATION.md`.
   We will not add a YAML format or an execution engine.
2. `verify_changes` owns the completion report. It answers four things separately:
   implementation status, technical quality gates, functional verification and overall
   verdict. Every check gets one of `PASS`, `FAIL`, `NOT_RUN`, `BLOCKED` or
   `NOT_APPLICABLE`, and the verdict cannot be `PASS` while a required check did not run.
3. Product, design and security context live in optional `docs/PRODUCT.md`,
   `docs/DESIGN.md` and `docs/SECURITY.md`. Two checkpoints of the working loop tell
   agents when to open them and when to open `docs/VERIFICATION.md`. The checkpoints
   open the generated region of every adapter and live in
   `adapters/templates/_skills_block.j2`, a governance path, so existing projects
   receive them. The documents are never imported into the initial context and never
   created or overwritten by `make template-sync`.

## Expected outcome

Checked by the first exploratory runs in the harness lab, candidate against v2.4.1:
agents open the one document the task touches, run the declared scenario, and report
an unrunnable scenario as `BLOCKED` or `NOT_RUN`. Tokens before the first edit stay
within about 10% of the baseline.

## Consequences

- A scenario costs a few lines of Markdown and works with every runtime, including
  small local models.
- Nothing executes the scenarios in CI. One that must always run belongs in `tests/`.
- Reports are claims by the agent. A runner that needs certainty re-runs the commands.
- An unfilled template costs a short read until someone fills it in or deletes it.

## Observed outcome

Pending: the decision has not been shown to work yet.

- **2026-12-24, first candidate, one exploratory run per configuration (4), no control
  arm.** Did not hold as written. The rule was then the last bullet of the skill-routing
  list, and `docs/VERIFICATION.md` was named only inside the skill. One agent of four
  opened the product document, none reached the scenarios through the harness, and two of
  four left out a required check that could not run. An example in the guide also
  overlapped with the task, which weakens the runs that looked right. Decisions 2 and 3
  were reworded after this; the reworded version has not been measured.

## Alternatives considered

- **A YAML file plus a runner.** Rejected: it duplicates Make and pytest, adds a
  parser and a way to execute arbitrary commands, and no project has needed it yet.
  Revisit if CI has to run the same scenarios as agents.
- **One verification skill per project type.** Rejected: seven more skills in
  discovery for one table of differences.
- **Keep the rule in `adapters/registry.toml`.** Tried in the first candidate and
  dropped: low visibility at the end of a list about skills, and a platform path that
  `make template-sync` never delivers.
- **Create missing documents during `make template-sync`.** Rejected: deleting one is a
  supported choice that every sync would undo. `docs/template-sync.md` has the explicit
  command.
- **Import the documents in every adapter.** Rejected: it charges every task for
  context few tasks need.

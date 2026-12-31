# ADR-0006: Carry only the skills that earned their place

- **Status:** Proposed (release candidate; accepted only after the lab validation below)
- **Date:** 2026-12-31
- **Deciders:** Marcos Soto
- **Related:** [ADR-0002](0002-skills-catalog-v3-metadata-overlays-routing.md),
  [ADR-0003](0003-a-project-carries-a-harness-level-not-the-whole-catalog.md),
  [ADR-0004](0004-memory-records-attempts-not-only-conclusions.md)

## Context

ADR-0003 made `minimal` the default level but kept every skill in the template:
`full` still carried 26. Every carried skill costs context in every session (its
description is listed natively by Claude Code, Codex and OpenCode), whether or not
it is ever opened. In `full` that was 5,712 description characters and 328 KB of
skill bodies.

A 2026-12-31 review measured use from four sources:

- **A client team's two repositories** built from this template (v2.0.0, never
  synced, so they carried `full`): skill artifacts, reply markers and PR formats
  across about 920 pull requests from about 11 people. `address_review` left its
  marker on 71 review comments from 4 people; `brainstorming` and `writing-plans`
  left 14 specs and 18 plans from 2 people per repository. Thirteen template skills
  left no trace at all. `requesting-code-review` and `finishing-a-development-branch`
  were displaced by project skills (review of a teammate's PR, a ticket-to-PR loop).
- **Local agent sessions** of the maintainer across Claude Code (December), Codex
  (March to December) and OpenCode (June to December). About eight skills carry
  almost all use; `plan_and_execute_feature` alone was used in 26 sessions across
  the three harnesses; `executing-plans`, `finishing-a-development-branch` and
  `bootstrap_company_brain` were never used.
- **The harness lab** (167 measured runs). Every skill a model opened without being
  asked was in `minimal`, except `test-driven-development` once under Codex. Small
  local models (27B, through OpenCode) opened none unasked in 18 runs. Removing the
  19 skills outside `minimal` from Haiku 4.5 gave 4/11 vs 3/11 (verdict *keep*,
  one case moved) while the full arm opened none of them.
- **Repositories built from the template**: `bootstrap_project` is rewritten at
  creation and never used again; `create_mle_agent_package` was rewritten for the
  LangGraph agent template, which carries its own.

Three kinds of duplication explained most of the unused weight: skills that only
one governed agent ever used (`validate_module_structure` by `reviewer`, and four
more), skills that repeat another skill or are emptied by the git-actions policy
(`executing-plans`, `subagent-driven-development`, `finishing-a-development-branch`,
`using-git-worktrees`), and specialists that belong to another repository.

## Decision

1. **`full` carries 13 skills (12 in a derived project).** Kept:
   `plan_and_execute_feature`, `systematic_debugging`, `verify_changes`,
   `research_current_info`, `brainstorm_quick`, `writing-plans`,
   `requesting-code-review`, `address_review`, `retrospective`, `brainstorming`,
   `generate_migration_plan`, `test-driven-development`, `bootstrap_project`.
2. **Five primitives move into the agent that used them.** `validate_module_structure`
   into `reviewer`, `generate_e2e_tests` into `tester`, `generate_implementation_docs`
   into `documenter`, `create_domain_contract` and `refactor_to_clean_architecture`
   into `implementer`. Each was a checklist of three to six rules.
3. **Four vendored skills are retired.** `executing-plans` and
   `subagent-driven-development` repeat `plan_and_execute_feature` in `execute_only`;
   `finishing-a-development-branch` and `using-git-worktrees` exist to merge, push
   and manage branches, which the git-actions policy forbids the agent.
4. **Four skills leave the template.** `create_mle_agent_package` (LangGraph agent
   template), `bootstrap_company_brain` (`company-brain-template`), `ui-ux-pro-max`
   and `writing-clearly-and-concisely` (their upstream repositories).
5. **Every retired name resolves.** The nine retired or folded names are aliases in
   `adapters/registry.toml`, so an old prompt, plan header or downstream project
   lands on the replacement. Moved-out skills get no alias: they have no replacement
   here.
6. **`minimal` gains `address_review`** (8 skills), the only skill outside it with
   measured use by a team.
7. **`make init` excludes `bootstrap_project`** in the derived project at every
   level. It stays in the template repository, where it is the entry point.
8. **Small and self-hosted models get no separate level.** They do not open skills
   unasked, so their rules must live in files that are always loaded:
   `LOCAL_AGENT.md` is the single source for output discipline, and the
   `local_model_32k` block of `plan_and_execute_feature` now points to it. The
   debugging protocol stays both in `AGENTS.md`/`OPENCODE.md` and in
   `systematic_debugging` on purpose: the adapter is the channel that reaches them.
9. **Three memory refinements from the client team move upstream:** an attempt is a
   fix that shipped and then failed (a failed rerun inside the debugging loop is
   not), a shipped fix not yet observed is `Pending`, and `retrospective` reads the
   pull request's review threads and closes `Pending` attempts. `/retro` delegates to
   `retrospective` as `/verify` delegates to `verify_changes`, and the Stop-hook
   reminder fires once per branch instead of every turn.

## Validation required before this is accepted

The lab rule (ADR-0086 of the harness lab) applies: nothing is cut on usage alone.
The candidate is staged in the personal harness lab and measured against v2.5.0:

- catalog cut (`full` vs `full` minus the 14 removed skills) per cell: Claude Haiku,
  a frontier Claude model, Codex, and a local 27B model through OpenCode, three
  discriminating cases plus an easy control, three repetitions per arm;
- the rewritten skill texts with `refine-skill`;
- the local-model ladder: no harness, notes only, notes plus `minimal`, notes plus
  `minimal` with the skill asked for;
- Hermes Agent by a manual run outside the lab.

The candidate is accepted when every cell gives `removable` (no pooled loss, success
interval above −5 points, cost within 20%), no cell gives `keep`, and the full arm
never opened a removed skill. A `keep` is rerun to five repetitions on the case that
moved before the candidate is rejected or amended.

## Consequences

- The derived project's catalog drops from 26 to 12 skills: 2,790 description
  characters (−51%) and 146 KB of skill bodies (−55%). The generated adapter block
  drops from 6.4 KB to 5.4 KB.
- A project that used a retired skill by name keeps working through its alias; one
  that needs a moved-out skill installs it from where it now lives.
- Routing scenarios for retired skills became alias scenarios; the `specialist` and
  `hidden` scenario tags are gone because no shipped skill has those visibilities.
  The engine still supports both.
- Release is minor (2.6.0) and protocol stays 2: a governance sync deletes the
  retired skill directories and the engine is unchanged.

# AutoResearch Fallback Policy

Use this skill-local policy when the Brain Researcher MCP is unreachable,
older than `2026-07-31`, or missing a required discovered operation. It keeps a
copied Skill usable without relying on repository-level adapters.

## Allowed degraded work

- Announce the unreachable, version-mismatch, or missing-capability condition.
- Create or update only the local `GOAL.md`, `DATASETS.md`, `inputs/`, and
  `outputs/` workspace.
- Mark locally drafted artifacts as proposals or exploratory material.
- Preserve the last observed server state and identifiers without alteration.

## No local substitute

Do not simulate a persisted loop transition, accepted CandidateBundle,
server-side artifact, Society record, human reward, launch approval,
authorization, run, watch result, or scientific outcome. These lifecycle
surfaces have no safe local fallback.

If discovery fails after `server_info`, stop before the affected call. If the
server contract is older than the Skill minimum, do not invoke this workflow's
state-changing operations. If a required operation disappears mid-campaign,
retain the last returned stage and action revision rather than choosing a next
state locally.

## Closeout

Report the local workspace separately from server state. Include the exact
missing capability, the last authoritative outer-loop stage if known, and the
next live discovery step. Use `unknown` or `unobservable` for server-owned
surfaces that could not be read; never convert degraded local work into
campaign or scientific completion.

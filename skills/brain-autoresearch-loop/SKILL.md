---
name: brain-autoresearch-loop
description: Coordinate a portable, human-gated Brain Researcher AutoResearch campaign through live MCP discovery. Use when creating or resuming a Goal workspace, submitting a CandidateBundle, arranging reward-blind Society review, waiting for human reward or launch approval, watching a registered run, or closing a campaign without overstating execution or science.
---

# Brain Autoresearch Loop

## Overview

Use this as a thin client workflow around the live Brain Researcher MCP
contract. The client owns its local Goal workspace and collaboration; the
server owns durable campaign state and gated actions. A prepared packet,
review memo, or approval request is not an executed analysis or a scientific
outcome.

The complete lifecycle is currently verified against the hosted Brain
Researcher MCP, or another server that exposes the same discovered contract at
version `2026-07-31` or newer. The public core foundations alone do not provide
these lifecycle operations. A self-hosted server with an older or partial
surface must follow the fallback policy and stop before the missing action.

## Contract minimum and discovery

1. Call `server_info` first. This skill requires public
   `contract_version >= 2026-07-31`. Read the returned capabilities, available
   profiles, and discovery guidance. If the version, profile, or required
   capability is absent, report the mismatch and stop or use the server's
   documented degraded path.
2. Use `tool_search` to discover both the loop-profile reader and every
   lifecycle operation by intent, for example: `loop profile policy`,
   `autoresearch goal`, `CandidateBundle`, `reward-blind Society review`,
   `human reward launch`, and `autoresearch run watch`. Do not invoke
   `loop_profile_get` from memory before discovery.
3. Use `tool_get` to inspect the returned loop-profile operation, then invoke
   it for `codex_autoresearch_v1`. Require that exact returned profile for this
   workflow and treat its policy as authoritative over this document.
4. Call `tool_get` again immediately before each state-changing MCP call. Use
   its live argument schema, required confirmations, and returned identifiers;
   never copy a schema from this skill or invent a parameter from memory.
5. Treat a curated stable-tool list as an entry point, not a complete runtime
   inventory. A tool not already visible may still be discoverable; a tool not
   returned by discovery is unavailable for this campaign.

## Create the local Goal workspace

1. Ask the user for a local workspace location if one is not already in
   scope. Copy `templates/workspace/GOAL.md` and
   `templates/workspace/DATASETS.md`, then create `inputs/` and `outputs/`.
2. Fill `GOAL.md` with the question, bounded claim, non-goals, decision rule,
   stop rule, and named human gates. Keep it a proposal until the server
   returns a persisted handoff or state reference.
3. Fill `DATASETS.md` with logical dataset labels, access state, provenance
   notes, and unresolved eligibility. Do not put credentials, private paths,
   participant identifiers, or unapproved data into the workspace.
4. Keep raw inputs in `inputs/` and local drafts or reviewable artifacts in
   `outputs/`. Refer to files relative to the Goal workspace. Local artifacts
   remain client-side unless a discovered MCP operation explicitly accepts
   them.

## Run the persisted campaign

1. Resume an existing authoritative loop when the server returns one;
   otherwise initialize a new loop with profile `codex_autoresearch_v1` only
   after the goal is bounded. Read the current snapshot before every
   transition. Reuse returned action IDs, revisions, handoff references, and
   `next_action` exactly; never reconstruct them from chat.
2. If the new snapshot is `TASK_DRAFT`, follow only the server-issued
   `next_action` and its revision-bound action until the server returns
   `DISCOVERING`. Prepare the Goal handoff only when the exact profile is
   `codex_autoresearch_v1` and the persisted outer-loop stage is
   `DISCOVERING`; otherwise stop and report the mismatch. Goal preparation
   creates a coordination record, not a workspace, execution plan, or
   authorization.
3. Perform allowed local exploration in the Goal workspace. Record what was
   inspected, what is missing, and whether each artifact is exploratory,
   confirmatory, or only a proposal.
4. Discover the submission operation and its current schema. Submit one
   terminal `CandidateBundleV1` only when it accurately lists the bounded
   candidate, relative `outputs/` artifacts, limitations, and exact
   `terminal_status` accepted by the live schema. Do not invent lifecycle
   fields.
5. Branch on that exact `terminal_status`:
   - For `candidate_ready`, and only for this status, use a discovered artifact
     operation if needed, then prepare review and convene Society.
     Materialization does not make an artifact canonical execution evidence.
   - For `closed_no_candidate` or `technical_failure`, stop immediately. Do not
     materialize artifacts, prepare review, convene Society, request reward, or
     request launch. Record the client Goal activity as complete while the
     persisted outer loop remains `DISCOVERING`.
   - For any status not returned by the live schema, stop and report a contract
     mismatch.
6. On the `candidate_ready` branch, freeze the complete reward-blind review
   packet before convening Society.
   Use the generic review protocol in
   `references/generic-campaign-protocol.md`. For a Codex collaboration
   session, additionally read `references/codex-native-society.md`; that
   topology is client-specific and must not be applied to another client.
7. Submit the panel only through the discovered review operation and only with
   the schema returned by `tool_get`. Society may assess eligibility and risks;
   it must not see or synthesize a human reward, choose a portfolio, approve a
   launch, or authorize computation.
8. At the reward gate, present the eligible directions and their review basis
   to the human. Wait for an explicit, authenticated human ranking through the
   discovered gate operation. Do not infer a reward from review prose, a
   preferred candidate, or silence.
9. After the server selects or prepares a confirmation episode, stop at the
   launch gate. Request launch only after the human gives the exact explicit
   confirmation required by the live schema. A preparation or authorization
   record is not a launch.
10. When a launched run returns a run reference, use the discovered watch
   operation with its cursor and bounded wait controls. Persist the returned
   cursor locally, avoid busy polling, and read terminal state from the server
   rather than from elapsed time.

## Closeout and honesty

Report these independently: local workspace status, client Goal status,
Goal-handoff status, CandidateBundle `terminal_status`, persisted outer-loop
stage, Society review, human reward, launch approval, runtime state,
artifact availability, and scientific outcome. Use the exact labels and status
vocabulary in the closeout ledger from
`references/generic-campaign-protocol.md`; do not replace them with convenient
synonyms or mark a local workspace `complete`. A complete client Goal does not
make the outer loop `COMPLETE`. Only report a scientific outcome when the
authoritative server record explicitly persists one. A completed watch,
terminal control state, or generated report alone is not scientific acceptance.

If a profile/tool is missing, a review is incomplete, a human gate is pending,
or a run cannot be watched, say so and leave the campaign at its returned
state. Do not replace an unavailable server action with a local simulation,
background service, or fabricated completion.

## Anti-patterns

- Do not hard-code MCP schemas, action IDs, revisions, tool prefixes, service
  endpoints, or deployment settings.
- Do not expose reward information to Society before its review is frozen.
- Do not claim that review, preparation, authorization, or watching launched
  computation or established a result.
- Do not place raw sensitive data, secrets, private paths, or participant IDs
  in the workspace, examples, or final handoff.
- Do not use the Codex-specific topology as evidence that another client ran a
  panel.

## Resources

- `references/generic-campaign-protocol.md` — client-neutral campaign and
  reward-blind review rules.
- `references/codex-native-society.md` — a Codex-only ten-role advisory panel.
- `references/fallback-policy.md` — portable degraded-mode and stop rules.
- `templates/workspace/` — sanitized `GOAL.md`, `DATASETS.md`, and empty
  `inputs/` / `outputs/` directories.

## Example requests

- "Set up a Goal workspace for a human-gated research campaign."
- "Resume this Brain Researcher campaign and tell me which human gate is open."
- "Prepare a reward-blind Society review, but do not launch anything."
- "Watch the registered run and give me an honest closeout."

# Generic AutoResearch Campaign Protocol

This reference is client-neutral. It describes a review and control discipline,
not a Brain Researcher MCP schema, executable workflow, or authorization.
Read the live schema before every state-changing call.

## Campaign record

Keep one durable campaign record with a bounded question, explicit claim scope,
candidate set, decision rule, stop rule, and named human owner. A local Goal
workspace is useful evidence and coordination context, but the server's current
loop snapshot is the authority for persisted lifecycle state.

Preserve server states exactly when they are returned:
`TASK_DRAFT`, `DISCOVERING`, `REVIEWING`, `AWAITING_REWARD`, `SELECTING`,
`AWAITING_LAUNCH_APPROVAL`, `EXECUTING`, `SYNTHESIZING`, and `COMPLETE`.
Do not replace them with friendly aliases in a control handoff.

## Recommended sequence

| Stage | Client responsibility | Required boundary |
| --- | --- | --- |
| Draft | State the question, claim limit, non-goals, and stopping condition. | A draft is not a committed hypothesis or experiment. |
| Explore | Inspect permitted inputs and write candidate artifacts. | Mark exploratory work; keep unresolved data/access issues visible. |
| Submit | Send one complete CandidateBundleV1 with an exact live `terminal_status`. | Submission stores a handoff; it does not judge science or execute work. |
| Branch | Continue only for `candidate_ready`; stop for `closed_no_candidate` or `technical_failure`. | A stopped client Goal leaves the persisted outer loop at `DISCOVERING`. |
| Review | On the `candidate_ready` branch, freeze a reward-blind packet and obtain independent advisory memos. | Reviewers do not receive reward information or select a winner. |
| Reward | Present eligible directions and review basis to the human owner. | Only the human supplies the reward/ranking required by the server. |
| Prepare | Request the server's selected confirmation/launch handoff. | Preparation is not authorization or a launch. |
| Launch | Obtain the exact explicit human confirmation required by the live schema. | Never infer approval from prior agreement or a review verdict. |
| Watch | Read the server-owned run stream with bounded cursor polling. | Control-plane completion is not a scientific conclusion. |
| Close | Reconcile campaign state, artifacts, gates, and outcome fields. | State missing evidence and pending gates rather than filling gaps. |

## Reward-blind Society review

Enter this phase only after a submitted CandidateBundle has exact
`terminal_status: candidate_ready`. A `closed_no_candidate` or
`technical_failure` bundle ends the client Goal activity without opening
Society, reward, or launch gates.

Freeze the candidate set and evidence packet before review. Give each reviewer
the same immutable scope, the artifacts they need, and a mandate to identify
support, contradictions, assumptions, and decisive missing evidence. Keep the
following separate:

- Advisory eligibility or risk assessment.
- Human reward/ranking and portfolio choice.
- Human launch approval.
- Server-owned authorization and execution.
- Runtime completion, scientific validity, and report readiness.

An incomplete panel, missing artifact, or unresolved conflict is a review
status, not a negative scientific result. A panel may recommend clarification,
revision, or stopping, but it cannot create authority by wording alone.

When the live review response gives a Society decision, preserve its exact
public value: `eligible`, `revise`, `reject`, `abstain`, or `panel_incomplete`.
The human reward gate remains separate even after an `eligible` decision.

## Gate discipline

At each returned gate, display the current state, exact action requested, and
what remains unknown. Submit only the action and confirmation the server asks
for. If an action expires or its revision changes, re-read the authoritative
snapshot and ask the human again when the live schema requires it.

Never substitute a locally chosen candidate, a chat summary, or an old action
reference for a current server-issued action. Never use a review memo as a
human confirmation.

## Closeout ledger

Use a compact ledger with one status per row:

| Surface | Honest status values |
| --- | --- |
| Local workspace | draft, updated, blocked, or not created |
| Client Goal | active, complete, blocked, or not started |
| Goal handoff | absent, prepared, submitted, or rejected |
| Persisted outer loop | exact server-returned state |
| Society review | not started, incomplete, submitted, or advisory result available |
| Human reward | not requested, pending, recorded, or declined |
| Launch approval | not requested, pending, approved, or declined |
| Runtime | not launched, queued, running, terminal, or unobservable |
| Artifact availability | absent, local only, server materialized, or canonical execution evidence |
| Scientific outcome | not established, explicitly recorded, or needs review |

Only use a stronger status when the corresponding authoritative surface
actually returns it. Preserve an explicit negative close or a blocked state;
do not convert it into a silent new round.

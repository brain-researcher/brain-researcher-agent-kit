# Goal

## Research question

<!-- State one bounded question. -->

## Claim boundary

<!-- State what a future result could and could not support. -->

## Candidate directions

<!-- List logical candidate labels only. Keep selection pending until human reward. -->

## CandidateBundleV1 drafting checklist

<!-- Re-fetch the live schema before submission. CandidateBundleV1 identifies
itself as `br.autoresearch_goal_candidate_bundle.v1`; these are field-name
reminders, not a wire-format template. -->

- Terminal record: `schema_version`, `terminal_status`, `research_question`.
- Candidate-ready content: `hypothesis`, `prediction`, `falsifier`,
  `primary_test`, `controls`, `development_summary`, and `reproduction`.
- Evidence and limits: `output_artifacts`, `limitations`, `deviations`, and
  `failed_attempts`.
- Fixed exploratory boundary: `isolation_assurance=client_unattested`,
  `scientific_status=exploratory_only`,
  `confirmation_requirement=independent_fresh_confirmation_required`,
  `confirmation_eligible=false`, and `scientific_acceptance=false`.

Choose `terminal_status` only from the live schema. Do not invent lifecycle
fields in the bundle.

## Decision and stop rules

<!-- State what evidence would advance, revise, or stop the campaign. -->

## Human gates

- Reward/ranking: pending explicit human decision.
- Launch approval: pending explicit human decision after server preparation.

## Client Goal status

<!-- Track the local Goal activity separately from server lifecycle state. -->

## Current persisted outer-loop state

<!-- Copy the exact state returned by the server; do not translate it. -->

## Known limitations

<!-- Record access limits, missing inputs, and unresolved assumptions. -->

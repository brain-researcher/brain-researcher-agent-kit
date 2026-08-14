# Codex-Native Society Panel

This is a **Codex-client-specific** collaboration topology. Use it only when
the active Codex session can create and observe child tasks. Other clients must
use the client-neutral protocol in `generic-campaign-protocol.md` and must not
claim to have run this panel.

The root task coordinates the review and is not one of the ten reviewers. The
panel is advisory and reward-blind: it cannot rank candidates, approve a
launch, authorize computation, or establish a scientific outcome.
Enter this topology only for a submitted CandidateBundle whose exact
`terminal_status` is `candidate_ready`.

## Fixed ten-role topology

| Phase | Exact `role_id` | Mandate | Depends on | Exact peer follow-up target |
| --- | --- | --- | --- | --- |
| Primary | `lineage_commitment_auditor` | Check frozen inputs, lineage, and stated commitments. | — | — |
| Primary | `result_gate_auditor` | Check result-gate status and conclusion boundaries. | — | — |
| Primary | `statistics_spin_auditor` | Check statistical interpretation and sensitivity assumptions. | — | — |
| Primary | `method_assumptions_auditor` | Check analysis choices, assumptions, and missing checks. | — | — |
| Primary | `neuroimaging_validity_auditor` | Check modality, space, and domain-validity limits. | — | — |
| Primary | `scope_overclaim_auditor` | Check wording, generalization, and unsupported claims. | — | — |
| Cross-review | `evidence_cross_reviewer` | Reconcile lineage, result-gate, and statistics findings. | First three primary roles | `result_gate_auditor` |
| Cross-review | `methods_scope_cross_reviewer` | Reconcile methods, domain validity, and scope objections. | Statistics, method, neuroimaging, and scope primary roles | `method_assumptions_auditor` |
| Cross-review | `adversarial_red_team` | Search for decisive conflicts, hidden assumptions, and missing evidence. | All primary roles | `statistics_spin_auditor` |
| Integration | `society_integrator` | Synthesize bounded advisory conclusions, disagreements, and next questions. | All cross-review roles | — |

The required peer edges are exactly:

- `evidence_cross_reviewer → result_gate_auditor`
- `methods_scope_cross_reviewer → method_assumptions_auditor`
- `adversarial_red_team → statistics_spin_auditor`

## Procedure

1. Freeze a reward-blind packet: question, claim boundary, candidate set,
   evidence/artifact references, known limitations, and decision rule. Exclude
   the human ranking, portfolio preference, launch intent, and any unapproved
   data.
2. Create the six primary child tasks with only the packet and their mandates.
   Collect their written memos before starting the dependent cross-review tasks.
3. Create the three cross-review tasks with the relevant primary memos. Each
   must complete its exact listed peer edge rather than merely summarize its
   earlier memo.
4. Create the integrator only after the cross-review tasks complete. The
   integrator must list agreement, disagreement, unresolved risks, and a
   bounded advisory recommendation without selecting a winner.
5. Record only observed child-task identities, completion states, and memo
   references. If the collaboration surface cannot produce or observe all ten
   roles and three peer follow-ups, label the panel `PANEL_INCOMPLETE`.
6. Convert the observed panel into the live `society_panel` submission only
   after `tool_get` provides the current review-packet schema. That schema is
   authoritative for model, reasoning, provenance, task identity, and memo
   requirements. The server, not this document, decides whether the panel
   advances the campaign.

## Client boundary

Use the Codex collaboration primitives available in the current client; do not
assume a particular model, reasoning setting, task identifier format, remote
service, or deployment configuration. Do not imitate missing child reviews as
prose personas. Do not describe a local task tree as a server-side Society
record until the server has accepted it.

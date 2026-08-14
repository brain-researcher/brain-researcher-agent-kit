#!/usr/bin/env bash
# Offline evaluator for the sanitized AutoResearch workflow fixture.
set -euo pipefail
demo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ ! -s "$demo_dir/expected_output/workspace_manifest.json" ]]; then
  echo "expected_output fixture is missing." >&2
  exit 2
fi

python -m evals.runner --demo autoresearch-goal-workflow

#!/usr/bin/env bash
set -euo pipefail

# Applies GitHub repository rulesets protecting main and develop (no direct pushes,
# no force pushes, no deletion, required fast-tier + Unity-tier status checks).
# Run AFTER the initial push creates main and develop on paul-ber/nachos-rumble.

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

active_user="$(gh api user --jq '.login')"
if [[ "$active_user" != "paul-ber" ]]; then
  echo "FAIL: gh active account is '${active_user}', expected 'paul-ber'." >&2
  exit 1
fi

gh api -X POST repos/paul-ber/nachos-rumble/rulesets \
  --input "${REPO_ROOT}/.github/rulesets/branch-rulesets.json"

echo "PASS: branch rulesets enforced on main and develop."

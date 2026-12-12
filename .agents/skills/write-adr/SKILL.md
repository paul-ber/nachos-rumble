---
name: write-adr
description: Draft or update an Architecture Decision Record in docs/adr/ with verified current sources, licenses, EU territorial validity, free-tier hard caps, and public-repo redistribution checks.
---

# Skill: write-adr

Use this skill when making or revisiting a significant technical decision or adding any third-party dependency.

## Workflow

1. Find the next sequential ADR number under `docs/adr/NNNN-short-kebab-title.md`.
2. Verify current versions, licenses, pricing, free-tier caps, and recent vendor changes on the web before writing. Never trust stale training data.
3. Audit every candidate against the hard rules in `AGENTS.md`:
   - €0 permanently (no payment method, no converting trial, hard caps only).
   - Exact license, commercial use, EU validity (France), output ownership, attribution, and public-repo redistribution.
   - For every free tier: document exact limits, quota-tracking strategy, and output/data terms.
   - Note any impact on a potential future WebGL build.
4. Structure the ADR with:
   - Title, `Status: Proposed`, `Date: YYYY-MM-DD`
   - Context & Decision Criteria
   - Options Evaluated (with license & free-tier table)
   - Comparison Matrix & Recommendation
   - Quota Tracking & Safeguards (if a free tier is used)
   - Consequences & Risks
   - Required footer: `Sources`, `Assumptions`, `Open Questions`, `Confidence`
5. Ask Paul before adding any new third-party runtime dependency or accepting a license.

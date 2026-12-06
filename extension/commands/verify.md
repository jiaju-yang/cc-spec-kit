---
description: Verify architecture and report remaining risks
---

# Verify architecture

Input: $ARGUMENTS

Run `python3 .specify/extensions/cc-architecture/scripts/check.py --root . --impact <feature-impact.json>`
using the actual feature impact path. Report the exit status and diagnostics.
Also review contracts, implementation, tests, system invariants and approval
evidence; report gaps as unverified, not passed. The checker validates declared
metadata only and does not discover actual code dependencies or prove behavior.

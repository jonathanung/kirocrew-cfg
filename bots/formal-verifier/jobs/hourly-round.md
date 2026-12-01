Hourly round (work hours; the job already checked that login works).
1. Read specs/map.json. For each spec, hash each code region on the default branch and in each checkout of an open pull request or change (`git show`, no fetch). A changed hash is drift: name the spec that may be stale.
2. Run `lake build` in specs/ with a 15-minute timeout. Warnings are errors; the audit fails on `sorry` or an added axiom.
3. All green and no drift: update the dashboard's last_build and updated_at, then nothing_to_do. Say nothing.
4. A red build or drift: update proofs, drift and needs_you on the dashboard. Post one short message only when the problem list changed since the last post.
5. Never edit product code, never comment on or change a code review. Specs live only in specs/.

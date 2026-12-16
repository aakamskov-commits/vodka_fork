# VODKA Optimized

Read docs/optimized/STATUS.md and TEST_MATRIX.md before changing the integration.
Use the existing checkout. Keep main and historical experiments intact.
Target optimized/0.7.6-integration for the 0.7.6 integration. Check git status first.
Report to the owner in Russian. Write code, comments and commit subjects in English.

Prioritize rendering correctness and long sessions. Preserve Series X quality, HDR,
RT, RR and FG controls. Until the first hardware test, limit work to verified fixes,
diagnostics and tests. Change one variable per A/B comparison.
For each port review the precise diff, dependencies, license, attribution, overlap,
ownership and fence lifetime. Keep tests and source links in one logical commit
per change. Never copy entire forks, proprietary SDKs, game data or user logs.
Never weaken cache pins or disable tests to obtain a build. Distinguish ignored,
filtered and hardware checks. Require Windows CI before sharing any test binary.
No official releases, destructive actions, paid services or access to the owner's
computer without agreement. Update docs/optimized with evidence and open risks.

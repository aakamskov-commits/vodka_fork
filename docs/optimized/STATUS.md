# Handoff

Branch optimized/0.7.6-integration. Base 0f331e0. See ARCHITECTURE.md for
the review and KNOWN_ISSUES.md for remaining uncertainty.

Linux passed 137 Rust library tests (two benchmarks ignored), launcher shell
checks, ten Python archive tests, three Node tests and analyzer self-tests.
The four source checks in v072_cache_compat.rs passed via rustc --test linked
to Cargo-built larp-shader, larp-pipeline and blake3. No shipped binaries tested.
The CI helper accepted seven pipeline tests and rejected an empty filter.

[Original Windows job](https://github.com/aakamskov-commits/vodka_fork/actions/runs/49812913928)
targets 04d6935 only. Check Actions against the exact head before use.
The original workflow did not enforce nonempty filters. No physical GPU
validation yet. Follow TEST_MATRIX.md before considering further ports.

Windows runs 49816881734 and 49818112174 exposed an ignored-only lease_tests
selection. The capacity test now runs without a device. The COM reuse check
still requires hardware. Verify the newest run by SHA.

[Windows af7cf79](https://github.com/aakamskov-commits/vodka_fork/actions/runs/49819436846)
passed the guarded selections, packaging and SHA-256 verification. Use it as the
first hardware baseline. The subsequent offline analyzer adds --compare and
per-checkpoint shader and pipeline counters. It works with existing logs.

## After the first 825a4ba sessions

The owner reported no texture flicker in the tested session. With a 768 MiB
reserve and stable internal resolution, the last run had 535 logged hitches,
166 with GPU waits >= 50 ms, minimum paired headroom 180 MiB and no observed
budget crossing. The 2,266 no_room events are aggregate relocation refusals.
The older build cannot distinguish the causes. Avoid attributing all to OOM.
Run the controlled worker/off comparison in scripts/optimized/README.md.
No change to the default compaction policy or rendering quality.

## Retention follow-up

In a different run, a DLSS round trip coincided with AliasPool rising
from 876 to 1430 to 1484 MiB. In the fixed-resolution 768 MiB reserve run
AliasPool stayed at 876 MiB. RayTracing peaked at 1460 and ended at 925 MiB.
These observations alone do not prove a leak. See BACKPORTS.md under
scripts/optimized for the selected #961 changes. Hardware impact is open.
The alias change covers exact releases of tracked members only. It cannot
reclaim live references or infer ownership from a reused address. A late
batch may require another queue drain. Test both scenarios before drawing
conclusions about long sessions.

At fixed resolution Copies reached 1366 MiB and finished at 1066 MiB.
Estimated DXGI usage outside accounted pools and their heap slack rose
from roughly 1680 to 2150 MiB. Individual
pool readings were rounded down in old logs. Use unattributed_card_mb
on new builds. Start with the steady route in scripts/optimized/README.md.
The Windows build of c6f6ef6 passed before the retention changes. Verify
the run for the new head before distributing any new test package.

## First long 6eb0280 session

[Windows run](https://github.com/aakamskov-commits/vodka_fork/actions/runs/49884850856)
passed. During 196 minutes on the 12 GB RTX 5070 with copy bins, Worker
and no reserve override, 929 of 442800 observations met or exceeded the
budget. The worst paired deficit was 546 MiB. Across 492 summaries
Copies peaked at 961 MiB and AliasPool stayed at 876 MiB. Two adjacent
summaries near the main burst show Geometry rising from 1132 to 1680 MiB
and Streamed from 1349 to 1908 MiB. Free space inside layer heaps later
reached 1281 MiB. This includes partial heaps. The residual outside the
layer rose too. No individual leak is proven. The run ended with a device
hang after usage recovered. Its cause is unknown. The owner prioritizes
VRAM optimization. Follow the geometry comparison in scripts/optimized/README.md.

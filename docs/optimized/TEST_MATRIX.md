# Verification

From the repository root with Rust 1.98.1:

    cargo test --locked --lib -p larp-core -p larp-formats -p larp-pipeline -p larp-deflate -p larp-opus
    python3 scripts/optimized/analyze-log.py --self-test
    bash linux/tests/launcher.sh
    python3 -B -m unittest discover -s linux/tests
    node --test scripts/tests/issue-logs.test.mjs

Windows commands and individual filters live in .github/workflows/optimized-windows.yml.
Run each selection through scripts/optimized/check-tests.py. Check the summaries
for nonzero passes and inspect ignored tests. Source guards exclude shipped_replacements,
which requires the matching release DXC outputs. Check that separately after staging.
On a physical Windows D3D12 adapter run in isolation:

    cargo test --locked -p larp-gpu --lib lease_tests -- --ignored --test-threads=1
    cargo test --locked -p larp-gpu --lib idle_back_reopens_after_abandonment_and_detach -- --ignored --test-threads=1
    cargo test --locked -p larp-gpu --lib placedrt::tests -- --ignored --test-threads=1

The lease and deferred-list checks require isolated pools. Three placed RT probes cover adapter charges and enhanced-barrier placed targets. Do not
interpret software rendering or CI as Blackwell evidence.

## Evening run

Verify dist/vodka-win64.zip against dist/SHA256SUMS.txt before extracting to
a fresh folder. Keep the prior build. Use a user-supplied game and record build,
driver, profile, DLSS mode and start time. Target 1440p Series X, HDR, hardware
RT, RR and 2x FG. Leave reserve and ping-pong unset. Warm up once, then use a
repeatable route for up to three hours. Note timestamps with UTC offset for skin
whitening, reflections, flicker, stalls and recovery. Stop on device loss.
Use scripts/optimized/README.md to create a local bundle. Compare matched
warm sessions, changing only one variable. Check 9–9.5 GiB and pressure 0–1
as goals. Measure real and generated FPS independently.

For a cache comparison, keep the same cache directory and use Full shader
preparation. Record cached and newly translated counts. Repeat the same route
and run the current analyzer with --compare on a multi-session launcher log.
Compare startup to startup and render phases to render phases. Do not infer
a full translation from a warm manifest miss alone.

Post-session guard: Windows CI runs mips::maintenance::, compaction_,
descriptor::shader_heap_tests and host::hitch_ via nonempty selections.
Run the worker/off pair in scripts/optimized/README.md on hardware. Check
resident memory, pressure, visible detail and >=50 ms GPU waits per minute
on the same route. Old logs have no per-present relocation breakdown.

## Retained GPU references

Windows CI selects completed list tests, dirty masks, poolheap reset tests
and primary view generation reuse. These checks do not execute GPU work.
On hardware follow the fixed-resolution and round-trip tests in
scripts/optimized/README.md before changing compaction. Compare AliasPool,
Textures, Copies, RayTracing, free_in_layer_heaps_mb, actual DXGI headroom
and waits at matched checkpoints. Check for additional stalls during alias
cleanup, stale materials, corruption and device loss.

Prioritize fixed resolution. Compare default copy bins with ASTRA_COPY_BINS=0
before the DLSS round trip or disabling the compaction worker. Run
ownedslab::tests, allocators::tests and hostmem::tests on Windows. The
synthetic sparse-survivor case exercises placement accounting only. Check
the actual driver cost of extra small heaps in the hardware comparison.

## Dedicated geometry heaps

heaps::tests covers per-kind locks, routing, actual fallback, empty-heap
quotas, off-lock release and nonblocking telemetry. pipeline::manifest::tests
covers the runtime switch. Hardware comparison instructions are under
Geometry comparison in scripts/optimized/README.md. Watch for additional
driver heap creation stalls, sparse mapping failures, missing geometry
and new hitches. Do not equate aggregate spare space with reclaimable VRAM.

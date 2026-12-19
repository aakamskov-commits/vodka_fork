# Verification

| Gate | Coverage |
| --- | --- |
| Local Rust | 149 passed and 3 ignored across core, formats, pipeline, deflate and opus libraries |
| Local cache | Five cache guards passed against the pinned archive. All five profiles rejected altered sources |
| Local tools | Analyzer self-test, offline bundle, Linux launcher script, 10 Python tests and 3 Node tests passed |
| Windows CI | Require nonempty targeted GPU tests, diagnostics memory tests, DirectStorage, shader translator, four source guards, release ZIP checksum and 183 replacement hashes |
| Hardware | Pending. Exercise NVIDIA and AMD separately. Hardware-only ignored tests remain unverified |

Use the [package guide](../../scripts/optimized/README.md). Match settings and
record cold preparation separately. Confirm the selected FG backend on warm
restart. Compare the same route at fixed resolution for at least two loops.
Record idle baselines, peaks, paired headroom, pressure, hitch counts per minute,
recovery and retained copies. Compare official 0.8.1 as a control where possible.
Review clothing, near textures, reflections, subtitles and menu motion separately.
Only then test a DLSS change or one optional override. Keep saves and caches.

The published v0.8.1 ZIP passed the full local replacement hash test. CI
repackages with verified DXIL and also runs the launcher's two normally
ignored release-pack checks. Inspect scripts/optimized/BACKPORTS.md before
changing shader inputs or the upstream release.

Windows release hash tests use Python 3 in isolated mode for SHA-256. CI
compares the final ZIP directly to the pinned archive as a second check,
including the exact member list and the guarded NVIDIA variant. A local
tampering fixture failed both checks on the modified DXIL as expected.

For the NVIDIA candidate, verify the scalar and vector DXIL row operands
with the zero enabled and disabled, the adapter and compute exclusions,
source fallback, shader key coverage and the original 183 replacement hashes.
Run focused shader tests with host and host plus diagnostics on Windows.
Compare warm restarts with b6953b7 and record material changes under camera
motion separately from reflection trails and whole-frame artifacts.

Check rain controls, scripted holds and delayed season sync in Windows CI.
Run the optional weather comparison in the package guide separately.

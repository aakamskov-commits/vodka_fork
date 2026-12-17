# Verification

| Gate | Coverage |
| --- | --- |
| Local Rust | 145 passed and 3 ignored across core, formats, pipeline, deflate and opus libraries |
| Local cache | Four source checks passed via rustc against freshly built libraries. Binary replacements require Windows |
| Local tools | Analyzer self-test, offline bundle, Linux launcher script, 10 Python tests and 3 Node tests passed |
| Windows CI | Require nonempty targeted GPU tests, diagnostics memory tests, DirectStorage, shader translator, four source guards, release ZIP checksum and 183 replacement hashes |
| Hardware | Pending. Exercise NVIDIA and AMD separately. Hardware-only ignored tests remain unverified |

Use the [package guide](../../scripts/optimized/README.md). Match settings and
record cold preparation separately. Confirm the selected FG backend on warm
restart. Compare the same route at fixed resolution for at least two loops.
Record idle baselines, peaks, paired headroom, pressure, hitch counts per minute,
recovery and retained copies. Compare official 0.7.7 as a control where possible.
Review clothing, near textures, reflections, subtitles and menu motion separately.
Only then test a DLSS change or one optional override. Keep saves and caches.

The published v0.7.7 ZIP passed the full local replacement hash test. CI
repackages with verified DXIL and also runs the launcher's two normally
ignored release-pack checks. Inspect scripts/optimized/BACKPORTS.md before
changing shader inputs or the upstream release.

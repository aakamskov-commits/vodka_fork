# Priorities

1. Require green Windows selections, portable build and matching checksum.
2. Run TEST_MATRIX.md on the target hardware. Preserve a matching diagnostics
   baseline. Do not import more experiments before a game session.
3. Reproduce the earliest marker. Compare cache warmth, queue delays, descriptor
   failures and pressure. Isolate one switch per run, keeping quality constant.
4. If needed, add opt-in resource age and last-fence counters, per-pool charts,
   measured frame-time percentiles and a conflict-checked marker. Measure overhead.
5. Review further ports individually with provenance, tests and rollback evidence.

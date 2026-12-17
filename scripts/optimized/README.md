# Optimized 0.7.7 test package

Extract dist/vodka-win64.zip into a fresh directory. Keep the matching
shader-replace directory intact. Preserve saves and caches. Use the same
driver, game data, authorized runtime DLLs and graphics settings for both runs.
Check the active FG provider in the launcher log. Allow shader preparation to
finish once and compare warm restarts. This is a regular release build without
the upstream release training profile.

Keep VODKA_OPT_VRAM_RESERVE_MIB unset for the first run. Positive requests
are clamped to 256–2048 MiB, capped at one eighth of the budget and can only
increase the normal margin. This is a target margin, never a hard cap.
LARP_FG_COPY_TRIM=0 disables the extra active FG copy trimming. Restart after
each change and change one variable at a time.

## Offline analysis

Use Python 3.10+ from this directory. The tool needs no network or dependencies.

```powershell
python analyze-log.py --self-test
python analyze-log.py launcher.log --compare
python analyze-log.py launcher.log --all --bundle sessions.zip
```

The bundle contains selected numeric telemetry, timestamps and session summaries.
Review it before sharing. Never upload game content or raw private logs.
Compare equal routes at fixed resolution, including a cutscene, a fast drive
and a repeat after returning to an idle scene. Track paired minimum headroom,
time near budget, logged hitches and recovery. Logical copies, physical heaps
and ray tracing counters overlap. Never add them together.

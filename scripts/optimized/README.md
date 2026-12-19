# Optimized 0.8.1 test package

Compare with b6953b7. Keep DLSS FG, RR, HDR, resolution, quality and driver
settings fixed. Check clothing and vehicle paint from the same moving camera
after warm-up. Leave promotion and reflection controls at their defaults.
Record the time and object if a colour swap recurs.

## Installation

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

## Weather checks

Start with both weather options off. Enable Rain Fix alone when the road
is wet but rainfall looks absent. F10 can change the rain override in play.
Then enable Dynamic Weather Fix in the launcher and restart. Compare free
roam, a mission and the return to free roam. The game controls the weather
during scripted transitions. Allow at least 15 seconds after the mission.
No setting here forces a storm or advances the clock.

The analyzer counts rain_initial_on/off, rain_started, rain_released,
weather_installed, weather_unlock and season_sync where available. These
describe hook activity. Check actual raindrops and transitions visually.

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

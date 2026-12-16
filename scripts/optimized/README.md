# VODKA Optimized — experimental diagnostics (0.7.6)

This branch is for controlled testing, not an official release. It contains no game files or personal logs.

## Changes

- One-time alias sharing policy log: explicitly requested or automatically selected from the first valid DXGI budget.
- Periodic VRAM peak, minimum budget, system budget, requested/effective margin, texture-detail hook and frame counters; pressure transitions include the card figures.
- Optional safety margin: `VODKA_OPT_VRAM_RESERVE_MIB`. Unset or 0 preserves upstream margin. Nonzero values are clamped to 256–2048 MiB and capped at one eighth of the current budget; the upstream margin remains a floor. This is a soft target, not a hard cap. It may reduce texture detail earlier or increase host-memory traffic.
- Do not use a zero/unavailable DXGI budget to permanently choose alias sharing or tight-budget mode, or to reject allocations that would be permitted with no figures.
- Offline log analyzer and Windows CI.

## A/B testing

1. Test stock 0.7.6 first. Keep resolution, console profile, texture detail, upscaler, RR, FG, and other settings identical between trials. Use the same save/route if possible.
2. Extract the experimental portable package to its own directory. Verify the SHA256 from the workflow artifact. Keep a backup of saves and configuration. Do not mix the official launcher and experimental runtime. Do not run automatic updates on the experimental installation.
3. First test the experimental build with no extra reserve. In a new PowerShell window:

   ```powershell
   Remove-Item Env:VODKA_OPT_VRAM_RESERVE_MIB -ErrorAction SilentlyContinue
   Start-Process .\vodka-launcher.exe
   ```

4. Close the launcher and runtime entirely before a second trial. Set an extra target margin of 768 MiB for that process only:

   ```powershell
   $env:VODKA_OPT_VRAM_RESERVE_MIB = '768'
   Start-Process .\vodka-launcher.exe
   ```

   Check `reserve_request_mib` and `effective_margin_mib` in the next card memory summary to verify inheritance. Remove the variable in the same shell to revert. Existing persistent LARP overrides are unchanged; keep them identical for both runs. No shader translation setting is changed by the reserve; cache reuse still depends on the runtime and other settings.

5. When the first flicker appears, note the time including offset (`Get-Date -Format o` in PowerShell) and what object flickers. Save the complete launcher log. Do not post raw logs publicly; they may contain local paths or other identifiers.

## Offline log analyzer

Requires Python 3.10+ and no third-party packages. Run from the checkout or artifact directory.

```powershell
py -3 scripts/optimized/analyze-log.py launcher.log
py -3 scripts/optimized/analyze-log.py launcher.log --all --csv samples.csv
py -3 scripts/optimized/analyze-log.py launcher.log --at 2026-01-01T21:30:00+03:00 --radius 60
py -3 scripts/optimized/analyze-log.py --self-test
```

The analyzer selects the last session containing memory summaries by default; with a marker it selects the containing session. Counts are based on logged events, not proof of causation. Pressure summary counts are sampled states, not continuous time. Reports and CSV stay local; no networking. Use actual timestamps, not the example date.

## Acceptance criteria

Compare first-flicker time, VRAM median/peak and paired minimum headroom, pressure level distribution, hitch counts per minute, visual quality and crashes. A successful build or unit test does not establish in-game stability. This integration includes NVIDIA promoted CBV changes and defaults ping-pong exchange to off. Allow a cold translation pass.

## Local diagnostic ZIP

After extracting the Actions artifact, run from its root with Python 3.10+.
Replace the example path and time with your own. Choose a new ZIP name per run.

    py -3 scripts/optimized/analyze-log.py launcher.log --all --bundle sessions.zip
    py -3 scripts/optimized/analyze-log.py launcher.log --at 2026-01-01T21:30:00+03:00 --bundle flicker.zip

Inspect the ZIP before sharing. It contains UTC times, selected numeric fields
and known event categories only. No raw lines or files are copied. Console
and CSV output are more detailed and should stay private.

## Compare cold and warm starts

    py -3 scripts/optimized/analyze-log.py launcher.log --compare

Use a log containing multiple Play sessions. Compare the same checkpoint
(startup or render phases) across runs with matching settings and driver.
Each checkpoint shows the latest cumulative counters. Never add checkpoints.
The hit percentage covers observed disk hits and successful new translations.
An empty cache object means no checkpoint was logged. Zero observations yield
a null percentage. Shader store failures indicate persistence problems.
Pipeline blob refusals and writes are separate from translated shader misses.
Use --all --bundle sessions.zip to include comparison.json for two or more
sessions with memory summaries. Cache-only launches appear in --compare.

## Texture compaction comparison

Use the same extracted build for both runs. Select its vodka.exe in Game &
Launcher. Keep the same driver, 1440p profile, DLSS Ultra Quality, RR, FG,
HDR, save and route. Warm the build first. Close the launcher and game fully
between runs. In PowerShell from the portable folder, reproduce the previous
768 MiB reserve for both trials:

    $env:VODKA_OPT_VRAM_RESERVE_MIB = '768'
    $env:LARP_COMPACT_TEXTURES = 'worker'
    Start-Process .\vodka-launcher.exe

For the second run, close both processes and use the same shell:

    $env:LARP_COMPACT_TEXTURES = '0'
    Start-Process .\vodka-launcher.exe

Close the shell to discard the overrides. Disabling compaction can retain
sparse heaps and increase memory use. Stop if pressure becomes severe.
Check for Worker and Off in the selected policy line and verify the reserve
in each run. Keep both runs long enough to reach the prior slowdown.

    py -3 scripts/optimized/analyze-log.py launcher.log --all --bundle comparison.zip

Compare the same duration of gameplay. The ZIP includes counts of logged
hitches with gpu_wait_ms >= 50, with and without observed relocation activity.
A null overlap means no slow waits with both counters available. The fields
mip_relocated_mib and mip_refused cover the interval between presents. Bytes
measure published allocations, not GPU transfer bytes. A wait may follow a
move later. Coincidence alone does not establish a cause.

The legacy no_room total includes mip_no_fit (no existing block fits),
mip_rejected (no density gain), and mip_other (other failures). These are
cumulative. Compare end values or deltas, never sums of successive reports.

## Memory retention comparison

Use a separate run for resolution changes. Keep compaction on Worker. After
warming the same save and fixed camera, wait for the pools to stabilize.
Repeat Ultra Quality to Quality and back three times. Wait at least a minute
at each setting. Compare the same resolution after each return. For the
steady route, keep resolution fixed and repeat the same loop. Record the
times of each return. Use the same reserve in both builds.

The ZIP timeline retains the known hostmem pool sizes and alias_cleanup
events (candidate keys and slots actually cleared). Slot counts do not
measure bytes freed. Each pool's tail_delta_mib compares the median of
the last five reports to the preceding five. Missing observations yield
null. Use the timeline for earlier peaks and steps. Memory retained after
each return is a lead to investigate. Different scenes, warming caches
and driver residency can also change the totals.

## First test for growth during gameplay

Keep the previous 768 MiB reserve, fixed DLSS, FG, RR and Worker mode.
Start from the same save and repeat a route for 40 minutes, returning to
the same view at intervals. Do not switch resolution. The integration
defaults to copy_bins=1. For a second run with only that change reverted,
close both processes, set $env:ASTRA_COPY_BINS = '0' and restart the
launcher from that PowerShell window. Check copy_bins=0 in the new log.

Compare Copies with copy_slab_live_mib and copy_slab_retained_mib at
matched returns. Capacity minus live ranges estimates stranded slab space.
The COM heap may live longer than the placement accounting. Do not add
these fields to Copies. Also compare allocators_alive, allocators_retired,
unattributed_card_mb and free_in_layer_heaps_mb. The signed difference
already deducts free layer heap space. Use the same reserve in both trials.

## Geometry comparison after 6eb0280

Use a warm session with the same profile, fixed DLSS, Worker and no
additional reserve to match the long 6eb0280 run. Keep the 6eb0280 folder.
Repeat the same city drive through the heaviest section and wait in the
same spot for two minutes afterwards. Record times. The new build defaults
to geometry_split=1. For a control run close both processes and launch
the same build from its portable directory in PowerShell.

    $env:LARP_GEOMETRY_TILE_HEAPS = '0'
    Start-Process .\vodka-launcher.exe

Close the shell afterwards. Normal launches from outside this shell use
the default again. Check geometry_split=0 on the control. Compare both
routes at similar Geometry and Streamed load. Look at peak and paired
headroom, time at level 4, at_budget_samples / budget_samples, long
GPU waits per minute and memory after leaving the city.

geometry_heap_mib includes geometry_free_mib. Those values describe
dedicated heaps still in the pool. card_buffer_free_mib covers general
card buffer heaps. streamed_free_mib is unused texture heap space.
These values overlap existing totals. Missing fields can mean a busy
lock or an older log. geometry_releases counts dedicated heap releases
and geometry_fallbacks counts successful fallback placements since launch.
Neither counter measures net VRAM returned to Windows.

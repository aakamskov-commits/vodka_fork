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

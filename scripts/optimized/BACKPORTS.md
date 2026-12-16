# Stability backport audit — VODKA 0.7.6

Baseline: upstream `0f331e0875b1fec4acfb663a098a4d4bd7bc0fdc`, plus the fork's diagnostic baseline `0c80e654a0fd031810d13b7071ebc8fb9ff8d421`.

Sources: Moonshine main at [24d5e8e](https://github.com/kyokoxdev/moonshine/commit/24d5e8e722f9735d1904ae4c7e8c7b95783d4507); [vodka-rdna](https://github.com/VGLALALA/vodka-rdna/tree/706416a850753b4217a851475c10a3bbea097ed1); [Tequila](https://github.com/recompdev/tequila/tree/8d7c1b247353e8973178cf8a552af6842e939f60). VODKA, Moonshine and Tequila declare GPL-3.0-or-later in their workspace manifests. Backports below use the original public VODKA PR patches, not a bulk copy of another fork. All exact old-line contexts were checked for unique matches in the target branch. Upstream license and source notices remain intact; author links below identify original contributors. CPU checks and game validation of the combined branch are separate gates.

| PR | Original GitHub author | Reason | Main risk |
| --- | --- | --- | --- |
| [#2669](https://github.com/skuza-oss/vodka/pull/2669) | HombaGay420 | Recover close texture detail after card-only pressure, even with full stream pool | More texture demand during recovery |
| [#2966](https://github.com/skuza-oss/vodka/pull/2966) | liandraraiane | Queue timing at info only with LARP_CARD_TIMES | Diagnostic overhead when enabled |
| [#2817](https://github.com/skuza-oss/vodka/pull/2817) | fantastic-candy | Retire resources retained by idle command lists | GPU resource lifetime; isolated D3D12 test still requires device |
| [#3242](https://github.com/skuza-oss/vodka/pull/3242) | Foam0 (Moonshine credits Egor Golikov) | Avoid redundant worker admission accounting with yielding disabled | Scheduler under load |
| [#2858](https://github.com/skuza-oss/vodka/pull/2858) | Ki4o112 | Fewer atomic writes on full pager releases | Extra atomic read; no proven speedup on this PC |
| [#3033](https://github.com/skuza-oss/vodka/pull/3033) | fantastic-candy | Skip RR guide preparation only on matching cached refusal | NGX fallback; two coordinated files |
| [#2757](https://github.com/skuza-oss/vodka/pull/2757) | fantastic-candy | Refresh idle/reused GPU copies that previously missed first use | Additional necessary transfer work, ordering on real GPU |
| [#3299](https://github.com/skuza-oss/vodka/pull/3299) | Agellar | Reduce redundant reservation-table scans | Long-session reservation workload |

The PR author handles above take precedence over contributor display names used in individual commit messages. No patches change the shader translator in the stability branch. Pipeline manifests may still need updating per executable identity.

## Integration additions (GPL-3.0-or-later)

- [#3213](https://github.com/skuza-oss/vodka/pull/3213), shiroaki193: promoted CBV row zero and ping-pong default. NVIDIA flicker reported fixed in short RTX 5080 test on 0.7.5; PR closed unmerged, not game-tested on 0.7.6, translator cache rebuild on all GPUs. Included in Integration only alongside the memory changes.
- [#3277](https://github.com/skuza-oss/vodka/pull/3277), Marukooh: empty D3D12MA block sweep. Exact patch conflicts with #2669 tests and changes the effective-budget placement policy, pressure floor and several FFI files. Only the Windows sweep was adapted, retaining the effective cap.
- AMD-specific shader changes, Tequila 150% draw distance, all-pipeline retention, VRS, dynamic LOD and RT-off stand-in lighting: do not enable by default for NVIDIA Series X stability testing.
- Integrated: #3020 idle upload memory, #3265 spare host lists, #2874 pipeline dedup, #3009 upload bounds, #3089 small reservation arena, #2964 placed render targets, #2976 pipeline creation, #2946 graphics state reuse. See the integration review in docs/optimized/ARCHITECTURE.md.

## Testing

Compare the existing diagnostic build first, then this branch. Use matching profile/settings, warm caches and the same route. Log first flicker time and actual settings; compare paired headroom, pressure, p99/hitches, GPU idle and CPU/queue waits. `LARP_CARD_TIMES=1` is optional and may add overhead, use consistently in paired measurements. Never publish raw personal logs.

## Integration sources

- [#3009](https://github.com/skuza-oss/vodka/pull/3009) — fantastic-candy
- [#3020](https://github.com/skuza-oss/vodka/pull/3020) — fantastic-candy
- [#3089](https://github.com/skuza-oss/vodka/pull/3089) — FinSeifert
- [#2874](https://github.com/skuza-oss/vodka/pull/2874) — fantastic-candy
- [#2964](https://github.com/skuza-oss/vodka/pull/2964) — x-nihil0, originally Rohan03x
- [#2946](https://github.com/skuza-oss/vodka/pull/2946) — fantastic-candy
- [#3265](https://github.com/skuza-oss/vodka/pull/3265) — FinSeifert
- [#2976](https://github.com/skuza-oss/vodka/pull/2976) — fantastic-candy
- [#2967](https://github.com/skuza-oss/vodka/pull/2967) — fantastic-candy
- [Moonshine FG copy retention](https://github.com/kyokoxdev/moonshine/blob/24d5e8e722f9735d1904ae4c7e8c7b95783d4507/crates/larp-gpu/src/dlssfg.rs) — kyokoxdev

## Post-session review

All three source Cargo workspaces specify GPL-3.0-or-later. PRs were open
at review. Each source commit was compared with its PR file diff.

- [#2770](https://github.com/skuza-oss/vodka/pull/2770) by fantastic-candy
  ([d190b2c](https://github.com/skuza-oss/vodka/commit/d190b2c82a87ff75664baf0c52abf63606265045)).
  [Moonshine](https://github.com/kyokoxdev/moonshine/commit/52d3cd69315fda1f4285dc8b83ec3c2976bcf0f2)
  also picked it up. Index groups before filtering aliases. SmallVec holds
  two handles inline. Three or more can spill. Many aliases can cost more.
  Keep ordering, publication checks, locks, GPU ownership and fences unchanged.
- [#2886](https://github.com/skuza-oss/vodka/pull/2886) by fantastic-candy,
  61b5ee0d2b6c46def3745112546e4e75bd24a920. Removes a Box::leak per
  registry change. Each thread retains its own peak range capacity. Generation
  checks add CPU work. Descriptor users must still keep their heaps alive.
  This addresses host memory only.
- [#3583](https://github.com/skuza-oss/vodka/pull/3583) by andrewpozdnakov7-jpg,
  bc0f15d448894c3ec1a3ce085051abd72367f3c2. Adapted publication telemetry
  with a second refusal counter, existing per-present sampler and separate
  refusal causes. No new resource references.

[Issue #3541](https://github.com/skuza-oss/vodka/issues/3541) reports an
8 GB post-sleep improvement with compaction off. Keep the worker default
pending a matched 12 GB test. #1580 and #1678 are already adapted in
maintenance.rs. #3351 changes placement headroom alongside our reserve.
#3279 changes native streaming policy. Neither is included. #3443 reduces
CPU descriptor copies during BLAS sizing, with no demonstrated RT heap
savings. #3572 helps large synthetic heap sets. The target log does not
establish a large scan. No RDNA-specific or Tequila cache policy imported.

[PR #961](https://github.com/skuza-oss/vodka/pull/961), weedeater-png,
e7695f302e101bdce61d7bc42fef5be559320a1d, GPL-3.0-or-later. Partial port.
Detach completed small-list allocator leases and shadow references before
the idle pass. Drop them outside the pool lock. Clear dirty card tracking
when clearing a recording. Recheck alias placement after invalidating the
released object's exact view generations. Keep the existing opt-out, three
submit frames, queue drain, slot generation and linger checks. No global
placement sweep, TLAS invalidation or changes to live placed textures.
Review feedback on the broader PR and reports on other versions are not
evidence of a VRAM fix on the target GPU.

## Steady resolution

- [#2008](https://github.com/skuza-oss/vodka/pull/2008) by likecrank-dotcom
  (8b42ef883ab0f635a869ce0c0a4640be6ccf48d0), via
  [Pierrespeick's 0.7.6 port](https://github.com/Pierrespeick/vodka/commit/20d178f5abaf0607f1bed164c5948c66b66fc443)
  and [andrewpozdnakov7-jpg's capacity fix](https://github.com/andrewpozdnakov7-jpg/vodka/commit/2c3620c1fe13513ff79b6772236021c11a84c068).
  GPL-3.0-or-later. Separate owned and uploaded copies by aligned size.
  Consume each range once, preserve resource heap holds and release replaced
  heap handles after unlocking. Keep shared slabs separate. Growth charges
  actual capacity. [RTX 4060 comparison](https://github.com/skuza-oss/vodka/pull/2008#issuecomment-7782372859)
  reports lower Copies at fixed resolution. One pair, different profile
  and first-run warm-up. Enabled by default in this integration test.
  Possible costs include more driver heap calls and one open slab per bin.
  Avoid #1441 range reuse without proving initialization and fencing.
- [#3308](https://github.com/skuza-oss/vodka/pull/3308) by hodenbaer,
  94641f1514b2a079bb87447b77cca7359ee2fb58, GPL-3.0-or-later.
  GPU accounting only. Excludes unrelated launcher and fixture changes.
  The signed residual includes unsynchronized sampling and potentially
  driver memory. Do not assign the residual to any specific feature.

## Streamed geometry

- [#2457](https://github.com/skuza-oss/vodka/pull/2457) by Arkenoz,
  890d3976ff39ba1bcd731094696688c1a5dc7aee, GPL-3.0-or-later. Based on
  the geometry portion of [#971](https://github.com/skuza-oss/vodka/pull/971)
  by weedeater-png. This revision supports the independent heap locks in
  0f331e0. The author reports 70 MiB less free space inside heaps at peak
  in an 8 GB RTX 3060 driving test. Different routes and cards can vary.
  Preserve our near-budget trim threshold. The only new heap kind serves
  sparse geometry tiles. Keep GPU unmap and retirement unchanged. Fall back
  to general card heaps on failure and return to the kind actually used.
  The runtime switch has a manifest regression check. No change to shader
  translation, texture quality, RT heaps or the budget reserve.

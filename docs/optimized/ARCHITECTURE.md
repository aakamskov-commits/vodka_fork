# Migration decisions

See [port attribution and source commits](../../scripts/optimized/BACKPORTS.md).
These decisions are relative to b6953b7 and upstream da4549a.

| Area | Decision | Reason |
| --- | --- | --- |
| #2757, #3033 | Port with regression tests | Missed copy activity and cached RR refusal checks remain distinct |
| #3020 | Port | Release completed idle upload buffers after unlocking, including low-RAM recovery |
| #2770, #3583, #3308 | Port | Maintenance scan grouping, hitch attribution and signed accounting gap supplement the release counters |
| Moonshine FG | Adapt | Invoke after the inactive path and before DLSS dispatch. Keep epoch, completion, queued Arc owners and warm identity checks |
| #2457 and 4 MiB geometry experiment | Use release | Producer-separated reusable slots, zeroing and retirement replace the old copy bins. CardGeometryTiles now has its own sizing and lifetime |
| #961, #2817, #3242, #3265 | Use release | Submission, alias and retirement paths changed. Avoid layering older ownership rules on top |
| #2967, #2858, #3299 | Defer | DirectStorage pressure eviction, pager admission and region tracking need fresh concurrency comparisons |
| #3009, #3089, #2964, #3277 | Defer | Separate upload admission, address space, placed RT and native allocator experiments need isolated measurements |
| #2874, #2946, #2976 | Defer | Cache and live pipeline sharing need separate preparation and concurrency coverage |
| #2966 | Defer | GPU timestamps change measurement overhead. Retain the release hitch counters |
| #2669 | Use release | A confirmed zero card floor allows detail recovery even with a full pool |
| #3894 | Port updated PR | Retain NVIDIA graphics workaround from b6953b7 |
| #1923 | Port behind existing option | Postpone season sync until the mission hands back control |

A zero budget gives no policy signal. A valid sample still charges heap growth,
in-flight slab reservations and intervening placements. Keep the upstream copy
cap separate from the optional fork margin. Budget extrema can occur at
different times. Only min_headroom_mb pairs each sample with its own limit.

Geometry and general pool snapshots use separate nonblocking locks. Missing
values mean unavailable. The analyzer maps the release slab counters to the
older field names. Signed DXGI differences, logical copy bytes and RT slab
usage can overlap. They do not establish a leak by themselves.

## NVIDIA candidate after the initial migration

Adopt only the material fix from #3213 via #3894. In both preparation and play,
user_zero_wanted gates the existing host zero on NVIDIA graphics stages.
For promoted table CBVs, add it to literal rows or add it in 16-byte units
before dynamic row selection. Preserve original root CBVs, compute behavior,
binding promotion and the release ping-pong setting. The latter affects a
separate reflection issue. Avoid changing replacements or quad masks in
the same comparison. See [credits](../../scripts/optimized/BACKPORTS.md).

The Optimized Windows job verifies the stock table, both reviewed source
digests and the rejection of each profile by the modified translator.
Ordinary release packaging still requires matching sources. Revisit the
test-only pins after any translator or release change.

# Integration review

Scope: 0f331e0..04d6935 (52 commits, 40 files, +4082/-276).
Static inspection and regression targets below. Original credits and links are
in scripts/optimized/BACKPORTS.md and the port commits. This is not a proof of
race freedom. The 19 requested changes plus DirectStorage are present.

| Port | Path and invariant | Remaining stress case |
|---|---|---|
|2669|cardmem unwinds near-band thinning when card pressure recovers|pool growth while DXGI budget falls|
|2966|host card_clock separates graphics, compute and overlap|compare queue stalls with CPU hitches|
|2817|list/thin retire_back clears pins and only discards untaken payloads|queued list held during abandonment|
|3242|thin ActiveWorker releases admission on yield/drop|starvation during repeated stream admission|
|2858|pager notifies eligible slot epochs on partial release and all sizes on budget release|waiter ordering under concurrent trim|
|3033|dlss refusal cache requires matching request and empty slot, rr checks guide layout|resize and HDR change after refusal|
|2757|memory refreshes slots after missed epoch even on list reuse|stale aliased copies after relocation|
|3299|regions bounds reservation gaps and republishes snapshots|reuse adjacent to arena decommit|
|3213|lower adds a host zero to promoted CBV row indices on NVIDIA graphics, excludes CS, ping-pong defaults off|driver folding on Blackwell|
|3277|texheap C ABI pointer/u64/i32 matches shim pointer/UINT64/int. D3D12MA checks empty metadata and minimum count under vector write lock, deletes after unlock|reclaim during texture migration|
|3009|pieces charges submitted copies separately from waiting reservations|cancel after concurrent drain|
|3020|staging checks outstanding cuts and completion fence, heapfeed drops outside lock|busy queue and RAM pressure|
|3089|xmem live slots under lock, memfree routes exact releases and bounds decommit|cross-thread free and immediate reuse|
|2874|pipeline/created skips indexed bodies while retaining missing shaders|interrupted cache writes|
|2964|placedrt uses a dedicated heap held by texture private data, waits on init fence and quarantines unconfirmed submissions|device loss and enhanced barriers|
|2946|pipeline/host compares state before sharing live inputs, retains owners across eviction|concurrent creation and eviction|
|3265|list lease distinguishes never-run spare from open list|reset racing deferred submission|
|2976|pipeline/make stores compact pending results including failures|worker panic and waiting consumers|
|Moonshine|dlssfg removes one idle pair under pool lock and drops outside, retaining recent peak plus spare|FG toggles with queued presents|
|2967|dstorage/inflate_cache tracks file generation across shards, active copies retain ownership|close during decode and reopen|

## Boundaries

XMem virtual addresses do not establish GPU completion. Alias Share can reuse
storage while deferred lists still reference descriptors. During compaction verify
old and new resources stay pinned through both queues' last uses. A free-list
entry, an Arc count or an empty heap alone cannot establish that ordering.
Placed RT initialization has a separate queue. Its fence covers the initial work
only. A failed signal can retain memory, so correlate failures with growth.

A zero budget is unavailable. The effective target subtracts the larger of the
baseline margin and the requested margin capped at budget/8. Compare paired
headroom rather than subtracting extrema recorded at different times.

The translator source pin is 3b9ccb80e803096a5b374dce143f7c351bfd8a64dc87b9bccffc15bfd361d7f9.
It covers normalized length-framed inputs, not the complete runtime key.
LARP_PINGPONG_EXCHANGE remains a shader input. FG copy trimming, XMem arenas
and placed RT selection affect lifetimes only. An executable change may still
invalidate warm manifests. Keep cold and warm runs separate.

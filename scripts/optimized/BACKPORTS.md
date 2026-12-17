# Optimized 0.7.7 provenance

Base [VODKA v0.7.7](https://github.com/skuza-oss/vodka/tree/6a4f304a73eb96a7ba3504a956ec93f4d6527614).
Selected changes from the [previous integration](https://github.com/aakamskov-commits/vodka_fork/tree/67b5b6b30b499bd23929dd2c521e09aa26c57c89).
The source projects and these adaptations use GPL-3.0-or-later. Original notices apply.

| Source | Author | Local source commit | Adopted behavior |
| --- | --- | --- | --- |
| [#2757](https://github.com/skuza-oss/vodka/pull/2757) | fantastic-candy | af7ab47 | Recheck GPU copies after missed activity on reused lists |
| [#3033](https://github.com/skuza-oss/vodka/pull/3033) | fantastic-candy | 3ae522b + 38b5dbe | Skip guide preparation only on matching refused RR request and empty slot |
| [#2669](https://github.com/skuza-oss/vodka/pull/2669) | HombaGay420 | 1badef4 | Restore near texture bands after card-only pressure subsides |
| [#3020](https://github.com/skuza-oss/vodka/pull/3020) | fantastic-candy | 5fd12f2 + 3b3f7da | Trim idle upload arenas with completed fences and release outside queue locks |
| [#2770](https://github.com/skuza-oss/vodka/pull/2770) | fantastic-candy | e249a02 | Group texture relocation candidates during the scan |
| [#3583](https://github.com/skuza-oss/vodka/pull/3583) | andrewpozdnakov7-jpg | 18a1c36 + 65b49f9 | Track relocation activity between presents and separate refusal reasons |
| [#3308](https://github.com/skuza-oss/vodka/pull/3308) | hodenbaer | 51f30d6 | Signed accounting difference in GPU summaries |
| [Moonshine](https://github.com/kyokoxdev/moonshine/blob/24d5e8e722f9735d1904ae4c7e8c7b95783d4507/crates/larp-gpu/src/dlssfg.rs) | kyokoxdev | 17ed9ad + 7800cb0 | Trim one idle pair during active generation, preserve upstream idle cleanup |

Fork diagnostics and zero-budget handling use 2b0331f, b2348a1, 03a02be, 373ca01,
e79f5de and 67f0b52 as references. Keep the 0.7.7 slab reservation accounting
and copy admission cap. All gameplay effects require hardware verification.

## Shader packaging

The upstream [v0.7.7 portable archive](https://github.com/skuza-oss/vodka/releases/download/v0.7.7/vodka-win64.zip)
has SHA-256 `33adef9bf127396137a40876e6ff0eae59da65ca95745c61224234db10961971`.
Its 183 shader files pass the original v072_cache_compat release hashes.
The previous launcher digest covered 182 members and omitted the new
6f225b641c5b0708.compute.dxil. Regenerate the aggregate from the verified
release pack. Keep all per-file guards and the tampering test intact.

CI checks the source tree identities and the download digest. It stages only
replacement DXIL from that release when compiler outputs differ. Metadata
must match byte for byte. Both executables are built from the fork.

## NVIDIA material flicker

[PR #3894](https://github.com/skuza-oss/vodka/pull/3894) by subbon, adapted
from [#3213](https://github.com/skuza-oss/vodka/pull/3213) by shiroaki193.
Cherry-picked 03139e6 and 5493e68ee412ca75edc918e17c1fde813d3ca9b6 from
the v0.7.7 base under GPL-3.0-or-later. See [#2396](https://github.com/skuza-oss/vodka/issues/2396).
The source fingerprint in the compatibility test comes from that exact
revision. Individual replacement checksums, disk formats and driver cache
keys are unchanged. The five release digest tables refer to older sources,
so the cache falls back to source keys. Expect a preparation pass on any GPU.

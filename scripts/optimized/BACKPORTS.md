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

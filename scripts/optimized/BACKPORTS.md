# Optimized 0.8.1 provenance

Base [VODKA v0.8.1](https://github.com/skuza-oss/vodka/tree/da4549a766325faecbd58d7c0b830b1614d2b44b).
Selected changes from the [previous integration](https://github.com/aakamskov-commits/vodka_fork/tree/b6953b7f8be191241c7a0572b927a156cb9c9aec).
The source projects and these adaptations use GPL-3.0-or-later. Original notices apply.

| Source | Author | Local source commit | Adopted behavior |
| --- | --- | --- | --- |
| [#2757](https://github.com/skuza-oss/vodka/pull/2757) | fantastic-candy | af7ab47 | Recheck GPU copies after missed activity on reused lists |
| [#3033](https://github.com/skuza-oss/vodka/pull/3033) | fantastic-candy | 3ae522b + 38b5dbe | Skip guide preparation only on matching refused RR request and empty slot |
| [#3020](https://github.com/skuza-oss/vodka/pull/3020) | fantastic-candy | 5fd12f2 + 3b3f7da | Trim idle upload arenas with completed fences and release outside queue locks |
| [#2770](https://github.com/skuza-oss/vodka/pull/2770) | fantastic-candy | e249a02 | Group texture relocation candidates during the scan |
| [#3583](https://github.com/skuza-oss/vodka/pull/3583) | andrewpozdnakov7-jpg | 18a1c36 + 65b49f9 | Track relocation activity between presents and separate refusal reasons |
| [#3308](https://github.com/skuza-oss/vodka/pull/3308) | hodenbaer | 51f30d6 | Signed accounting difference in GPU summaries |
| [Moonshine](https://github.com/kyokoxdev/moonshine/blob/24d5e8e722f9735d1904ae4c7e8c7b95783d4507/crates/larp-gpu/src/dlssfg.rs) | kyokoxdev | 17ed9ad + 7800cb0 | Trim one idle pair during active generation, preserve upstream idle cleanup |

Fork diagnostics and zero-budget handling use 2b0331f, b2348a1, 03a02be, 373ca01,
e79f5de and 67f0b52 as references. Keep the 0.8.1 slab reservation accounting
and copy admission cap. All gameplay effects require hardware verification.

## Optional weather

[PR #1923](https://github.com/skuza-oss/vodka/pull/1923) by YusufDemirtasGit,
bffecf8c99a5dd8d890cb4fc7198e8406508a08f, defers season sync through
scripted holds and post-mission grace. It requires Dynamic Weather Fix.
Rain Fix retains upstream behavior. Both controls remain opt-in.

## Shader packaging

The upstream [v0.8.1 portable archive](https://github.com/skuza-oss/vodka/releases/download/v0.8.1/vodka-win64.zip)
has SHA-256 `e12bd35aa927ef22825e6ae130b85f83de66baf06bf6e869c755f0d3662de040`.
Its 183 shader files pass the original v072_cache_compat release hashes.
The stock launcher fingerprint covers all 183 files. Keep it unchanged.

CI checks the source tree identities and the download digest. It stages only
replacement DXIL from that release when compiler outputs differ. Metadata
must match byte for byte. Both executables are built from the fork.

## NVIDIA material flicker

[PR #3894](https://github.com/skuza-oss/vodka/pull/3894) by subbon, adapted
from [#3213](https://github.com/skuza-oss/vodka/pull/3213) by shiroaki193.
Cherry-picked 468feba and 06a8f497e2cf4daab8a931876b3880e24b8e1b4b from
the v0.8.1 base under GPL-3.0-or-later. See [#2396](https://github.com/skuza-oss/vodka/issues/2396).
The source fingerprint in the compatibility test comes from that exact
revision. Individual replacement checksums, disk formats and driver cache
keys are unchanged. The five release digest tables refer to older sources,
so the cache falls back to source keys. Expect a preparation pass on any GPU.

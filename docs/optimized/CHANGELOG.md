# Optimized 0.7.7

- Start a separate branch on v0.7.7. Retain the release translator, replacement
  sources, copy reuse, RT and geometry allocation policies.
- Adapt selected memory fixes, idle FG trimming and diagnostics from 0.7.6.
  See [decisions](ARCHITECTURE.md) and [credits](../../scripts/optimized/BACKPORTS.md).
- Normalize slab metrics for comparisons and check the staged shader package.
- Correct the launcher fingerprint to cover all 183 official replacements.
  Stage verified release DXIL for reproducibility and run the real-pack
  launcher tests, including rejection of tampered shader bytes.
- NVIDIA test branch only. Apply #3894 to prevent literal promoted CBV row
  reads in translated graphics shaders. Keep the release reflection policy.

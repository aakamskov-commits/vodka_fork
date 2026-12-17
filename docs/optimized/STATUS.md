# Optimized 0.7.7 status

Current test branch optimized/0.7.7-nvidia-flicker starts at 833a1f1.
The only runtime change is the promoted CBV workaround in [#3894](https://github.com/skuza-oss/vodka/pull/3894).
See [test instructions](../../scripts/optimized/README.md). Visual verification
on hardware is pending.

Test branch optimized/0.7.7-integration starts at official v0.7.7 (6a4f304).
The independent 0.7.6 test branch stays at 67b5b6b. See [migration decisions](ARCHITECTURE.md)
and [verification](TEST_MATRIX.md). No performance or gameplay result is assumed.

Use the [Windows workflow](https://github.com/aakamskov-commits/vodka_fork/actions/workflows/optimized-windows.yml?query=branch%3Aoptimized%2F0.7.7-nvidia-flicker).
Check the exact branch head and a successful upload. The artifact includes
dist/vodka-win64.zip, checksums and the offline tools. Install separately.
Do not update either baseline in place.

# Integration history

- 0f331e0 — upstream 0.7.6 baseline.
- 04d6935 — combined memory, NVIDIA and DirectStorage work. See ARCHITECTURE.md.
- fcbb94e — reject empty Cargo selections, cover manifest and inflate cache,
  run all four source guards and verify the portable ZIP digest.
- d01c696 — local telemetry bundle and missing-budget handling.
- 7800cb0 — avoid warm manifest churn from the FG copy retention switch.
- ef21b80 / af7cf79 — surface failed filters, test idle list capacity without
  a GPU and reject overflow.
- Offline analyzer — compare cumulative cache counters across launches.
- e249a02 — reduce temporary allocations in texture candidate grouping (#2770).
- eb5b139 — replace leaked descriptor range copies with reusable snapshots (#2886).
- 18a1c36 / 65b49f9 — track mip relocation intervals (#3583) and refusal causes.
- Analyzer — compare long GPU waits and mip activity, preserving old logs.
- eb7894e — release completed small-list holds and clear idle card pins (#961).
- beb5e2f — defer late alias views until invalidation and GPU completion (#961).
- Pool reporting — preserve known pool sizes and exact cleanup counts in the ZIP.
- 8a17ba1 — split small local copy heaps by size and producer (#2008).
- 51f30d6 / e79f5de — log signed DXGI residual (#3308), local slab retention
  and command allocator counts without changing retirement policy.
- e4c846c — isolate streamed geometry in 4 MiB heaps with a runtime opt-out (#2457).
- 67f0b52 — report general buffer and geometry heap slack plus fallback counts.

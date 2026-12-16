# Open issues

- Long-session flicker, brief white materials, reflection instability and rising
  memory are user reports. VRAM exhaustion is one hypothesis. Compare stale
  bindings, copy epochs, alias transitions, RR fallback and queue timing.
- The combined build needs physical RTX 5070 validation. No evidence yet for
  sustained 60/120 FPS, three-hour stability or image quality equivalence.
- Linux cannot link the Windows shader validator (GetProcAddress and related
  APIs). Use Windows for the full translator suite.
- A sampled summary cannot establish 1% lows, dropped frames or per-draw
  causality. No hotkey is assigned. Record wall time with an offset.
- The telemetry ZIP retains timestamps. Review before sharing. Do not send raw
  logs, screenshots with identifying content, game assets or private paths.

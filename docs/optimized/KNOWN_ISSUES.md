# Open risks

- A changed translator and executable can invalidate parts of preparation even
  though both versions use VSH5. Keep caches and verify a second startup.
- Check clothing and vehicle material flicker on NVIDIA with the #3894 candidate.
- Cutscene and fast traversal pressure need repeatable measurements. A short
  spike alone does not distinguish delayed release, fragmentation and a leak.
- Test active FG trimming with repeated toggles, resize and queued frames.
  LARP_FG_COPY_TRIM=0 disables this extra path.
- The portable build uses the repository release script without upstream PGO
  training. Its performance can differ from the official binary.

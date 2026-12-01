# Exposure ledger: study-021

Which traces were looked at, by whom, and what was seen, before the seal.

| When | Traces | What was seen | Why |
|---|---|---|---|
| 2026-12-01 13:25 | backprop, hotspot: first 60,000 requests only | runtimes, hits, migrations, dominant reuse and candidates from both the original simulator and the reimplementation | simulator fidelity check |
| 2026-12-01, after 13:28 | backprop, hotspot: full traces | every arm of the design, including the prefix-profile arm, for both schedulers | development-slice baseline and the discriminating-power check |

Not opened by any run so far: bfs, bptree, cpd, kmeans, lud, pennant, quicksilver (7 of 9 traces). The reading stage looked at the paper's figures for all 9, which shows the reported values but not our simulated ones.

After the seal, 2026-12-01 13:38 to 13:39: the sealed run (results/extension/) opened the 6 cohort traces in full (bfs, bptree, cpd, kmeans, lud, pennant), every arm and both schedulers. quicksilver, the reserve, is still unopened (1 of 9 traces).

After the seal, 2026-12-01 13:45: the clean rerun (results/extension-rerun/) opened the same 6 cohort traces again, and the validator re-hashed those 6 trace files. No other trace was opened; quicksilver, the reserve, is still unopened (1 of 9 traces).

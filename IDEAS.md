# Ideas: study-021

## Candidates

1. Prefix profile. Build the reuse histogram from the first 10% of requests instead of the full trace, keep everything else, and compare slowdown from the best and trial counts. Targets the full-trace requirement (Section IV.A). Cost: the same simulations as Cori.
2. Visible stopping rule. Replace "stop at the best candidate" with "stop after the first trial that does not improve", and measure how many units stop early at a worse period. Targets the open stopping rule (Section IV.C).
3. Equation 1 against the code. Compute the dominant reuse with Equation 1's (N-i) times repeat-count weights and with the code's reversed-linspace weights, and compare chosen periods. Targets the weighting mismatch noted in READ_COVERAGE.json.
4. Reuse bin size. Repeat Cori at 500, 1,000 and 4,000-request bins. Targets the stated granularity sensitivity (Section IV.D).

## Novelty check

Not searched (quick depth). The closest paper I already met in the reading is the Cori paper itself: Section IV.D names granularity sensitivity and Section IV.A says the hardware study used manual loop instrumentation in place of full traces, but neither tests a partial profile. Citing papers and later work were not searched, so novelty is unverified.

## Chosen hypothesis

Candidate 1, the prefix profile.

Mechanism: a prefix of 10% of the requests cannot contain reuse distances longer than the prefix, and repeats near the end of the full trace are missing, so the prefix's dominant reuse should come out lower than the full-trace one (development slice: 1,000 against 9,003 on backprop, 6,233 against 8,384 on hotspot). A lower dominant reuse gives a finer candidate grid that starts at shorter periods. The hypothesis is that this costs more trials but does not cost slowdown: the finer grid still contains a period near the best one.

Prediction, on the held-out traces:

- Slowdown from the best, prefix minus full-trace Cori, trace-level mean: a tie within plus or minus 5 percentage points (90% interval inside the margin).
- Prefix trials higher than full-trace trials on most units, rising with the ratio of the two dominant reuses (the mechanism check).

Outcomes that can be told apart: tie (interval inside plus or minus 5 points), prefix better (interval below 0), prefix worse (interval above 5), non-inferior (interval below 5 but reaching past minus 5), or inconclusive. If the slowdown ties but the dominant reuse does not fall, the finer-grid mechanism is not the reason and the result is reported that way.

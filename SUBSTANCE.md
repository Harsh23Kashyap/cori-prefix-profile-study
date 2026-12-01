# Substance: study-021

## What an expert learns

In the paper's own simulation, Cori tuned from a reuse histogram of the first 10% of requests tied with full-trace Cori (mean minus 2.16 points over 6 traces, 90% interval minus 4.89 to plus 0.57, margin 5), at a cost of more trials (10.67 against 7.83 over 12 units).

## Strongest objection

The tie rests on 6 traces and a lower bound only 0.11 points inside the margin, and the negative mean comes from 2 of 12 units (cpd_10000 and pennant_leblanc, predictive scheduler) where full-trace Cori's long dominant reuse missed the best period. On those 2 traces the prefix avoids a weakness of the full-trace histogram, which is not evidence that partial profiling works in general. On 4 of 12 units the prefix dominant reuse collapsed to the 1,000-request bucket width, which lands its candidates on the reference grid itself.

## Auditor verdict

Accept (auditor, 1 Dec 2026). The extension is a sealed, prespecified comparison on 6 traces whose tie verdict a separately written validator (200 of 200 checks, 13 of 13 planted corruptions rejected) and a clean rerun (0 differences) both reproduce. The write-up states the objection above next to the result: the lower bound is 0.11 points inside the margin and 2 of 12 units carry the mean. It is narrow, not thin.

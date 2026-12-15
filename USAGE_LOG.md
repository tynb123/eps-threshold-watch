# Usage log

## 2026-12-15 — Oracle earnings threshold

- Market rule: adjusted/non-GAAP EPS strictly greater than $1.93 settles YES; equal or below settles NO.
- Reported non-GAAP EPS: $2.04 (checked against Oracle's official investor-relations release on 2026-12-15 morning, Singapore time).
- Tool verdict on the recorded value: `YES` (`eps_watch.py --threshold 1.93`, EPS 2.04 > 1.93).
- Market outcome: settled YES on 2026-12-15.
- Note: this entry is a same-day validation record. The live earnings monitor did not trigger on this release; a backup check against the official IR source caught the number. The tool verdict above was run on the recorded EPS value, not presented as a live pre-settlement run.

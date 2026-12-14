# eps-threshold-watch

Judge an earnings release against a **strict EPS threshold** — and refuse to
guess when the number isn't in the source.

Prediction markets and "beat the number" contracts often settle on
*adjusted EPS strictly greater than X*. That is **not** the same as beating
analyst consensus: a print between consensus and the threshold is reported
as a beat and still settles NO. This tool makes that distinction mechanical.

## Usage

```bash
# From a saved earnings release
python3 eps_watch.py --threshold 1.93 --file release.txt

# From an investor-relations page
python3 eps_watch.py --threshold 39.37 --url https://example.com/ir/release

# Machine-readable
python3 eps_watch.py --threshold 1.93 --file release.txt --json
```

Output is one of:

- `YES` — adjusted/non-GAAP diluted EPS found and **strictly above** threshold
- `NO` — EPS found and **at or below** threshold (equal settles NO)
- `UNKNOWN` — no EPS found in the source text; the tool never invents one
  (exit code 2, so scripts can route it to a human)

## Rules it enforces

1. Only the source you hand it counts — no stale numbers, no consensus
   substituted for the print.
2. Strictly greater is YES; equal is NO.
3. Every verdict quotes the matched source snippet, so a human can audit it
   in seconds.

## Tests

```bash
python3 -m pytest tests/ -q   # or run the asserts with any runner
```

## License

MIT

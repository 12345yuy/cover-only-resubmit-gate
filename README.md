# cover-only-resubmit-gate

A small shell for one decision: during blind judging of a contest entry,
may you resubmit a version that changes **only the cover**, or would that
resubmission break the scope you agreed to?

It classifies each changed path as `cover`, `gameplay`, or `other`, then
applies a fixed rule order and returns a verdict with a next step. It does
not talk to any contest platform, upload anything, or judge quality itself.

## Where the idea comes from

From running a game entry through blind judging rounds in late December
2026. The entry was already submitted and scoring; a review pass agreed the
gameplay should stay untouched and only the cover art was worth improving.
The working rules that came out of that round were: change the cover only,
resubmit only if the new version is actually better than the live one, and
never drag the final submission into the last round. This repo distils
those rules into pure functions. Only the shape of the experience is kept;
no real entry, score, or platform data is included.

## Design notes

- Shell only: structure, configuration shape, and pure decision functions.
  No platform integration, no credentials, no real data.
- Pure functions in `src/core.py`; the CLI in `src/cli.py` is the only IO.
- Rule order is deliberate: empty change set first, then scope creep (any
  non-cover change blocks, even a README tweak, because "cover only" was
  the agreement), then rounds left, then the better-than-live check.
- Missing scores do not block, but they add an `improvement_unverified`
  warning; resubmitting in the final round adds `final_round_risk`.
- Related but different shells: a submission-window build gate decides
  *when* to build, an author-rate gate decides *who wrote* the code; this
  one decides *what may change* in a resubmission.

## Usage

```bash
cat > input.json <<'EOF'
{"changes": ["assets/cover.png"], "current_score": 80,
 "candidate_score": 85, "rounds_left": 2}
EOF
python3 src/cli.py input.json
```

Output is JSON with `verdict`, `cover_changes`, `non_cover_changes`,
`warnings`, and `next_step`. Exit codes: `0` allowed cover-only resubmit,
`1` blocked (scope creep or not better), `2` blocked (no rounds left or
no change).

`config.example.yaml` shows the configuration shape with invented values.
Never commit real identifiers or credentials; `config.yaml` is gitignored.

## Tests

```bash
python3 -m unittest discover -s test -v
```

Tests cover only the pure functions and the CLI exit codes, using invented
paths and scores.

## License

MIT. See `LICENSE`.

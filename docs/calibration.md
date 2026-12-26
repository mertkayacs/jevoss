---
description: Fit temperature scaling and conformal prediction thresholds, then interpret accuracy, calibration, coverage, and ranking metrics.
lastmod: 2026-12-25
---

# Calibration

A model is calibrated when its 0.8 answers are right about 80% of the time. Most models are close but not exact, and the gap depends on the domain and the language. JevOss fits two fixes on held-out data you trust.

```bash
jevoss --endpoint http://127.0.0.1:8000 calibrate my_labelled.jsonl --out calibration.json
```

## Temperature per question type and language

One temperature `T` rescales every distribution: `softmax(log p / T)`. `T > 1` softens an overconfident model, `T < 1` sharpens a timid one. The top option never changes.

By default, JevOss fits `T` by minimising negative log-likelihood, separately for each question type and language when a group has at least 150 decisions, and falls back to the type, then to one global value. The output uses the same keys the JevAlt engine reads (`choice:tr`, `score`, `default`).

Set `--min-group N` to change the cutoff for question types and type-language pairs in both fits. `N` must be a positive integer. With `--min-group 50`, exactly 50 Turkish choice decisions qualify for their own `choice:tr` temperature and thresholds. With 49, they fall back to `choice` if that type qualifies across languages, then to `default`.

The cutoff does not apply to the global `default`. All decisions contribute to the global temperature. Conformal thresholds exclude `noul` decisions and have a global fallback whenever at least one eligible decision remains.

Use `--coverage LEVEL` once per desired coverage level. Each level must be strictly between 0 and 1. The first occurrence of each level determines its order. For example, this fits only 0.85 and 0.9 instead of the default 0.8, 0.9 and 0.95:

```bash
jevoss calibrate my_labelled.jsonl --min-group 50 --coverage 0.85 --coverage 0.9 --coverage 0.85
```

## Conformal sets

Split conformal prediction turns probabilities into an option set. With `coverage = 0.9`, the target is for the set to contain the correct answer on 90% of new decisions. Clear cases may get a single option and unclear cases several.

The highest available rank depends on the group size. For `n` decisions, JevOss uses rank `ceil((n + 1) × level)`, capped at `n`. Above `n / (n + 1)` the requested rank exceeds the sample size. For example, at 0.99 with 50 decisions, the fitter uses the largest observed score (rank 50) because rank 51 is unavailable. A threshold in the file does not guarantee that a small group will reach the requested coverage.

JevOss stores one threshold per eligible group and coverage level. To request a set from JevAlt, use a level fitted above, such as `0.9`:

```json
{"state": "...", "questions": {"team": {...}}, "coverage": 0.9}
```

```json
{"team": {"choice": "billing", "probabilities": {"billing": 0.71, "technical": 0.24, "sales": 0.05}, "set": ["billing", "technical"]}}
```

Check the observed coverage on fresh labelled data from the same distribution. Recalibrate when your traffic changes.

## Reading the numbers

| Metric | Good direction | What it tells you |
|---|---|---|
| accuracy | higher | top option matches the label |
| Brier | lower | squared error of the whole distribution |
| NLL | lower | how surprised the model is by the truth |
| ECE | lower | gap between stated confidence and hit rate (15 equal-mass bins) |
| KL to gold | lower | distance to a reference distribution, when the suite has one |
| AUROC | higher | whether confidence separates right from wrong answers |
| coverage@5% | higher | largest share of decisions at a confidence threshold with at most 5% errors. Decisions with the same confidence are counted together. |

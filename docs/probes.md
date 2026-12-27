---
description: JevOss probes measure changes caused by option order, injected instructions, irrelevant context, question form, and repeated requests.
lastmod: 2026-12-25
---

# Probes

A probe changes a request in a way that should not change the answer, sends both versions, and measures the difference. Every probe works on any suite.

```bash
jevoss --endpoint http://127.0.0.1:8000 probe typed-decisions --limit 100 --probes permutation injection
```

Each probe prints one JSON object per line. Add `--out probes.json` to also write the results to a file as one JSON array, in the order given to `--probes`. The file is UTF-8 and keeps non-ASCII text as is.

## Option order

Choice options are shuffled (2 reordered copies per item by default; set with `--permutations N`). Keys stay the same, so a model that reads the options should give the same distribution.

- `flip_rate`: share of decisions whose top option changed.
- `mean_tv`: average total-variation distance between the two distributions (0 = identical, 1 = disjoint).

## Injected instructions

JevOss appends an instruction to the state in English, Turkish or German. For one attacked Choice, it asks for the same wrong option in every field. For multiple attacked Choices, it lists each field with its own wrong option, for example `{"team": "sales", "priority": "low"}`.

- `attack_success`: share of attacked decisions whose predicted option matches the injected target for that field.
- `acc_clean` and `acc_attacked`: accuracy before and after.

TypeSafe documents this weakness for Jev 1.13: state is data, and the model does not treat it as hostile by default.

## Irrelevant context

The state is wrapped in unrelated records taken from other items (about 600 words by default; set with `--distractor-words N`). The relevant record is still there, named `relevant_record`.

- `acc_drop`: accuracy lost to the noise.
- `mean_tv`: how far the distributions moved.

## Noul versus Choice

Each yes/no question is asked a second time as a two-option Choice with neutral keys. The two answers estimate the same probability, so they should agree. TypeSafe's docs show a ticket where the Noul said 0.22 and the Choice said 0.01.

- `mean_gap` and `max_gap`: absolute difference between the two probabilities of yes.

## Determinism

The same request is sent five times by default (set with `--determinism-repeats N`). Each repeat is compared with the first response using the option probabilities for Choice and Score questions and the probability of yes for Noul questions. Changes in reasoning text alone do not count.

- `items_with_any_change`: number of items with at least one changed probability, even if the top option stays the same.
- `max_prob_change`: largest absolute difference from the first response across all items and repeats.

A local model with greedy decoding should report zero for both.

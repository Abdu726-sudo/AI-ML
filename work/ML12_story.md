# ML-12 · Tell the Story

## Five-minute demo

- **0:00–0:45** — What FlyRank editors need: a shortlist of pages to review, not automated edits.
- **0:45–1:45** — Four monthly Search Console warehouse partitions; show the earlier feature window, later outcome window, and client-group split. Explain that the label is recorded impression decline.
- **1:45–3:15** — Display the paper's comparison chart. At 100 pages, logistic achieved 94% proxy precision versus 88% for a momentum rule. The client-bootstrap interval for average-precision improvement spans zero, so don't overstate the result.
- **3:15–4:15** — Discuss false leads. Six of the first 100 logistic picks were proxy negatives; even correct proxies need an editor to check seasonality and page history.
- **4:15–5:00** — Recommend a small side-by-side review with editor agreement and time cost recorded before adoption.

## Social draft (not posted)

I built an editorial refresh-review queue with the FlyRank ML internship warehouse. On held-out clients in a later period, logistic regression reached 94% Precision@100 against an observed decline proxy, versus 88% for a transparent rule. This does not estimate refresh lift; I'd compare the two queues with editors before changing the workflow.

## Employer-facing summary

I built a reproducible content-review ranking pipeline using 43.6 million daily records across four FlyRank warehouse partitions. I used nonoverlapping time windows and withheld entire client groups, comparing logistic regression to a transparent rule on the same holdout. The learned score identified 94 of the first 100 observed decline proxies versus 88 for the rule; the result is for decision support, not automated publishing.

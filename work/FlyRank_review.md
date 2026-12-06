# FlyRank · Refresh / Content Opportunity Scoring

## Review status

- ML-01–04: already submitted according to the portal. Existing notebooks were not changed.
- ML-05 / ML-06: not assigned. FlyRank archived those cards before the July cohort.
- ML-07: baseline notebook executed against the approved 30,000-row starter CSV. It prints two signal audits, produces a private ranked CSV, and gives ten case-review prompts. An editor should confirm the prompts against the actual pages before claiming manual adjudication.
- ML-08–10: executed starter-slice notebooks for modeling, validation and the editorial playbook. Review before submitting.
- ML-11, ML-12 and ML capstone: local paper/demo draft only. Do not submit the unpublished starter-slice draft as the final warehouse-backed study.
- The weekly order is self-paced. The capstone page does not impose a fixed eight-week deadline.
- Certificate: four of five ML assignments submitted; FlyRank requires one more and an accepted capstone to qualify.

## Reproduce

Run all cells in order from the repository checkout. The notebooks locate the checkout root. Install pandas, NumPy, scikit-learn, matplotlib, and Jupyter. The starter CSV already exists in the checked-out public repository; do not add new copies to any commit. The two CSV queues are ignored by Git and should never be shared. Re-run tests with `PYTHONPATH=. python -m pytest -q tests/test_refresh_review.py`.

AI assisted with drafting and implementation. The intern must inspect the notebook, verify interpretations, and approve any public or portal action.

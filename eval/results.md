# BriefReady evaluation results

Written by `eval/run_eval.py`; each run is appended. Scoring rules are explained at the top of that script.

## Before fixes: 2026-12-17, rule-only mode

- Model: none (rule-only mode)
- Test set: 12 team-written requests, 12 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| R1 | website | P -, R 0/1 | P 2/2, R 2/2 | P 6/7, R 6/6 | 3/3 | 0 |
| R2 | design | P -, R 0/1 | P 1/1, R 1/1 | P 7/8, R 7/7 | 3/3 | 0 |
| R3 | app | P -, R - | P 1/2, R 1/2 | P 6/7, R 6/7 | 2/2 | 0 |
| R4 | social | P -, R 0/1 | P 1/2, R 1/2 | P 6/7, R 6/6 | 4/4 | 0 |
| R5 | video | P -, R 0/3 | P 1/2, R 1/1 | P 4/7, R 4/5 | 3/3 | 0 |
| R6 | dashboard | P -, R 0/2 | P 1/2, R 1/1 | P 6/7, R 6/6 | 2/2 | 0 |
| N1 | website | P -, R 0/4 | P 0/2, R 0/1 | P 4/7, R 4/4 | 0/1 | 0 |
| N2 | video | P -, R 0/3 | P 2/2, R 2/2 | P 4/7, R 4/4 | 2/2 | 0 |
| N3 | app | P -, R 0/4 | P 2/2, R 2/2 | P 3/7, R 3/3 | 2/2 | 0 |
| N4 | **general** (want design) | P -, R 0/3 | P -, R 0/1 | P 5/9, R 5/5 | 1/1 | 0 |
| N5 | writing | P 1/1, R 1/5 | P -, R 0/1 | P 2/7, R 2/2 | 0/1 | 0 |
| N6 | dashboard | P 1/1, R 1/7 | P 0/1, R - | P 2/7, R 2/2 | - | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 1.00 (2/2) | 0.06 (2/34) |
| Unclear fields | 0.61 (11/18) | 0.69 (11/16) |
| Missing fields | 0.63 (55/87) | 0.96 (55/57) |
| Vague-term recall | | 0.92 (22/24) |

- Project type correct: 11/12
- AI suggestions rejected by the verifier (quote not in the request): 0


## Before fixes: 2026-12-17, AI mode

- Model: Sarvam sarvam-105b
- Test set: 12 team-written requests, 12 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| R1 | website | P 1/1, R 1/1 | P 2/2, R 2/2 | P 6/6, R 6/6 | 3/3 | 0 |
| R2 | design | P 1/1, R 1/1 | P -, R 0/1 | P 7/8, R 7/7 | 3/3 | 0 |
| R3 | app | P 0/1, R - | P 1/2, R 1/2 | P 6/6, R 6/7 | 2/2 | 0 |
| R4 | social | P 1/1, R 1/1 | P 2/3, R 2/2 | P 5/5, R 5/6 | 4/4 | 0 |
| R5 | video | P -, R 0/3 | P 0/1, R 0/1 | P 4/8, R 4/5 | 3/3 | 0 |
| R6 | dashboard | P 1/1, R 1/2 | P 0/1, R 0/1 | P 6/7, R 6/6 | 2/2 | 0 |
| N1 | website | P 3/3, R 3/4 | P 1/2, R 1/1 | P 4/4, R 4/4 | 0/1 | 0 |
| N2 | video | P 2/2, R 2/3 | P 2/2, R 2/2 | P 4/5, R 4/4 | 2/2 | 0 |
| N3 | app | P 2/2, R 2/4 | P 2/2, R 2/2 | P 3/5, R 3/3 | 2/2 | 0 |
| N4 | design | P 2/2, R 2/3 | P -, R 0/1 | P 5/7, R 5/5 | 1/1 | 0 |
| N5 | writing | P 5/6, R 5/5 | P -, R 0/1 | P 2/2, R 2/2 | 0/1 | 0 |
| N6 | dashboard | P 5/5, R 5/7 | P 0/1, R - | P 2/3, R 2/2 | - | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 0.92 (23/25) | 0.68 (23/34) |
| Unclear fields | 0.62 (10/16) | 0.62 (10/16) |
| Missing fields | 0.82 (54/66) | 0.95 (54/57) |
| Vague-term recall | | 0.92 (22/24) |

- Project type correct: 12/12
- AI suggestions rejected by the verifier (quote not in the request): 0


## After fixes: 2026-12-17, rule-only mode

- Model: none (rule-only mode)
- Test set: 12 team-written requests, 12 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| R1 | website | P -, R 0/1 | P 2/2, R 2/2 | P 6/7, R 6/6 | 3/3 | 0 |
| R2 | design | P -, R 0/1 | P 1/1, R 1/1 | P 7/8, R 7/7 | 3/3 | 0 |
| R3 | app | P -, R - | P 1/1, R 1/2 | P 7/8, R 7/7 | 2/2 | 0 |
| R4 | social | P -, R 0/1 | P 2/2, R 2/2 | P 6/7, R 6/6 | 4/4 | 0 |
| R5 | video | P -, R 0/3 | P 1/2, R 1/1 | P 4/7, R 4/5 | 3/3 | 0 |
| R6 | dashboard | P -, R 0/2 | P 1/1, R 1/1 | P 6/8, R 6/6 | 2/2 | 0 |
| N1 | website | P 1/1, R 1/4 | P -, R 0/1 | P 4/8, R 4/4 | 0/1 | 0 |
| N2 | video | P -, R 0/3 | P 2/2, R 2/2 | P 4/7, R 4/4 | 2/2 | 0 |
| N3 | app | P -, R 0/4 | P 2/2, R 2/2 | P 3/7, R 3/3 | 2/2 | 0 |
| N4 | design | P -, R 0/3 | P 1/1, R 1/1 | P 5/8, R 5/5 | 1/1 | 0 |
| N5 | writing | P 1/1, R 1/5 | P -, R 0/1 | P 2/7, R 2/2 | 0/1 | 0 |
| N6 | dashboard | P 1/1, R 1/7 | P -, R - | P 2/8, R 2/2 | - | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 1.00 (3/3) | 0.09 (3/34) |
| Unclear fields | 0.93 (13/14) | 0.81 (13/16) |
| Missing fields | 0.62 (56/90) | 0.98 (56/57) |
| Vague-term recall | | 0.92 (22/24) |

- Project type correct: 12/12
- AI suggestions rejected by the verifier (quote not in the request): 0

## After fixes: 2026-12-17, AI mode

- Model: Sarvam sarvam-105b
- Test set: 12 team-written requests, 12 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| R1 | website | P 1/1, R 1/1 | P 2/2, R 2/2 | P 6/6, R 6/6 | 3/3 | 0 |
| R2 | design | P -, R 0/1 | P 1/1, R 1/1 | P 7/8, R 7/7 | 3/3 | 0 |
| R3 | app | P -, R - | P 1/2, R 1/2 | P 6/7, R 6/7 | 2/2 | 0 |
| R4 | social | P 1/1, R 1/1 | P 2/2, R 2/2 | P 6/6, R 6/6 | 4/4 | 0 |
| R5 | video | P 2/2, R 2/3 | P 1/2, R 1/1 | P 4/5, R 4/5 | 3/3 | 0 |
| R6 | dashboard | P 2/2, R 2/2 | P 1/1, R 1/1 | P 6/6, R 6/6 | 2/2 | 0 |
| N1 | website | P 4/4, R 4/4 | P 1/1, R 1/1 | P 4/4, R 4/4 | 0/1 | 0 |
| N2 | video | P 2/2, R 2/3 | P 2/2, R 2/2 | P 4/5, R 4/4 | 2/2 | 0 |
| N3 | app | P 3/3, R 3/4 | P 2/2, R 2/2 | P 3/4, R 3/3 | 2/2 | 0 |
| N4 | design | P 1/1, R 1/3 | P -, R 0/1 | P 5/8, R 5/5 | 1/1 | 0 |
| N5 | writing | P 5/6, R 5/5 | P -, R 0/1 | P 2/2, R 2/2 | 0/1 | 0 |
| N6 | dashboard | P 6/6, R 6/7 | P -, R - | P 2/3, R 2/2 | - | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 0.96 (27/28) | 0.79 (27/34) |
| Unclear fields | 0.87 (13/15) | 0.81 (13/16) |
| Missing fields | 0.86 (55/64) | 0.96 (55/57) |
| Vague-term recall | | 0.92 (22/24) |

- Project type correct: 12/12
- AI suggestions rejected by the verifier (quote not in the request): 0

## Held-out: 2026-12-18, AI mode

- Model: Sarvam sarvam-105b
- Test set: `eval/heldout.json`, 6 team-written requests, 6 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| H1 | social | P 4/5, R 4/4 | P -, R 0/1 | P 4/4, R 4/4 | 0/1 | 0 |
| H2 | app | P 2/3, R 2/3 | P -, R 0/1 | P 5/6, R 5/5 | - | 0 |
| H3 | video | P -, R 0/4 | P -, R 0/2 | P 3/9, R 3/3 | 0/1 | 1 |
| H4 | website | P 2/2, R 2/4 | P 1/1, R 1/1 | P 4/6, R 4/4 | 0/2 | 0 |
| H5 | design | P 4/4, R 4/4 | P -, R 0/1 | P 4/5, R 4/4 | 0/1 | 0 |
| H6 | writing | P 3/3, R 3/3 | P 1/1, R 1/1 | P 4/4, R 4/4 | 1/1 | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 0.88 (15/17) | 0.68 (15/22) |
| Unclear fields | 1.00 (2/2) | 0.29 (2/7) |
| Missing fields | 0.71 (24/34) | 1.00 (24/24) |
| Vague-term recall | | 0.17 (1/6) |

- Project type correct: 6/6
- AI suggestions rejected by the verifier (quote not in the request): 1

## After AI vague detection: 2026-12-18, AI mode

- Model: Sarvam sarvam-105b
- Test set: `eval/testset.json`, 12 team-written requests, 12 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| R1 | website | P 1/1, R 1/1 | P 2/2, R 2/2 | P 6/6, R 6/6 | 3/3 | 0 |
| R2 | design | P 1/1, R 1/1 | P -, R 0/1 | P 7/8, R 7/7 | 3/3 | 0 |
| R3 | app | P -, R - | P 2/3, R 2/2 | P 6/6, R 6/7 | 2/2 | 0 |
| R4 | social | P -, R 0/1 | P 2/4, R 2/2 | P 5/5, R 5/6 | 4/4 | 0 |
| R5 | video | P 2/2, R 2/3 | P 1/2, R 1/1 | P 4/5, R 4/5 | 3/3 | 0 |
| R6 | dashboard | P 1/1, R 1/2 | P 0/3, R 0/1 | P 4/5, R 4/6 | 2/2 | 0 |
| N1 | website | P 3/3, R 3/4 | P 1/2, R 1/1 | P 4/4, R 4/4 | 1/1 | 1 |
| N2 | video | P 2/2, R 2/3 | P 1/1, R 1/2 | P 4/6, R 4/4 | 2/2 | 0 |
| N3 | app | P 2/2, R 2/4 | P 2/2, R 2/2 | P 3/5, R 3/3 | 2/2 | 0 |
| N4 | design | P 2/2, R 2/3 | P 1/1, R 1/1 | P 5/6, R 5/5 | 1/1 | 0 |
| N5 | writing | P 5/6, R 5/5 | P -, R 0/1 | P 2/2, R 2/2 | 0/1 | 0 |
| N6 | dashboard | P 6/6, R 6/7 | P -, R - | P 2/3, R 2/2 | - | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 0.96 (25/26) | 0.74 (25/34) |
| Unclear fields | 0.60 (12/20) | 0.75 (12/16) |
| Missing fields | 0.85 (52/61) | 0.91 (52/57) |
| Vague-term recall | | 0.96 (23/24) |

- Project type correct: 12/12
- AI suggestions rejected by the verifier (quote not in the request): 1

## Held-out, after AI vague detection: 2026-12-18, AI mode

- Model: Sarvam sarvam-105b
- Test set: `eval/heldout.json`, 6 team-written requests, 6 hand-labelled by the team

| Request | Project type | Confirmed | Unclear | Missing | Vague terms found | AI suggestions rejected |
|---|---|---|---|---|---|---|
| H1 | social | P 4/5, R 4/4 | P -, R 0/1 | P 4/4, R 4/4 | 0/1 | 0 |
| H2 | app | P 2/3, R 2/3 | P -, R 0/1 | P 5/6, R 5/5 | - | 0 |
| H3 | video | P 2/2, R 2/4 | P 0/1, R 0/2 | P 3/6, R 3/3 | 1/1 | 1 |
| H4 | website | P 3/3, R 3/4 | P 1/1, R 1/1 | P 4/5, R 4/4 | 2/2 | 0 |
| H5 | design | P 3/3, R 3/4 | P -, R 0/1 | P 4/6, R 4/4 | 0/1 | 0 |
| H6 | writing | P 3/3, R 3/3 | P 1/1, R 1/1 | P 4/4, R 4/4 | 1/1 | 0 |

| Overall (micro-average) | Precision | Recall |
|---|---|---|
| Confirmed fields | 0.89 (17/19) | 0.77 (17/22) |
| Unclear fields | 0.67 (2/3) | 0.29 (2/7) |
| Missing fields | 0.77 (24/31) | 1.00 (24/24) |
| Vague-term recall | | 0.67 (4/6) |

- Project type correct: 6/6
- AI suggestions rejected by the verifier (quote not in the request): 1


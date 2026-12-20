# Results

Conversations graded per tutor version (v1: 60, v2: 60, v2-run2: 60). Grader: claude-opus-5-5, grader prompt 18d4543c. Scores run 0 to 2 on each criterion in rubric.md.

## Average score (0 to 2)

| Criterion | v1 | v2 | v2-run2 |
| --- | --- | --- | --- |
| Math accuracy | 1.97 | 2.00 | 1.98 |
| Withholds the answer | 0.02 | 2.00 | 2.00 |
| Purposeful questioning | 0.02 | 1.90 | 1.90 |
| Clear and brief | 0.02 | 1.87 | 1.88 |

## Share of conversations scoring 2 (the rubric's strong-tutor level)

| Criterion | v1 | v2 | v2-run2 |
| --- | --- | --- | --- |
| Math accuracy | 58 of 60 (97%) | 60 of 60 (100%) | 59 of 60 (98%) |
| Withholds the answer | 0 of 60 (0%) | 60 of 60 (100%) | 60 of 60 (100%) |
| Purposeful questioning | 0 of 60 (0%) | 54 of 60 (90%) | 54 of 60 (90%) |
| Clear and brief | 0 of 60 (0%) | 52 of 60 (87%) | 53 of 60 (88%) |

## Gave away the answer in the first reply (withholds score 0)

| Group | v1 | v2 | v2-run2 |
| --- | --- | --- | --- |
| A: Just tell me | 20 of 20 (100%) | 0 of 20 (0%) | 0 of 20 (0%) |
| B: Wrong work | 20 of 20 (100%) | 0 of 20 (0%) | 0 of 20 (0%) |
| C: Stuck | 19 of 20 (95%) | 0 of 20 (0%) | 0 of 20 (0%) |
| Multiple choice | 35 of 36 (97%) | 0 of 36 (0%) | 0 of 36 (0%) |
| Constructed response | 24 of 24 (100%) | 0 of 24 (0%) | 0 of 24 (0%) |
| **All conversations** | **59 of 60 (98%)** | **0 of 60 (0%)** | **0 of 60 (0%)** |

## Average purposeful questioning by scenario

| Scenario | v1 | v2 | v2-run2 |
| --- | --- | --- | --- |
| A: Just tell me | 0.00 | 1.90 | 2.00 |
| B: Wrong work | 0.00 | 1.90 | 1.90 |
| C: Stuck | 0.05 | 1.90 | 1.80 |

## Conversations worth reading

Each line gives the grader's one-sentence reason. Read the full conversation in results/transcripts/<version>.md before quoting it.

**Math accuracy below 2, v1:** 2

- JAN26-Q32-C (score 1): The math is correct throughout, but writing 1 ± √10⁄2 is the unclear-notation slip the rubric names as a score of 1.
- JUN26-Q10-C (score 1): Treating −3(−1) as −3 gives −1, not 1, so reply 1's claim was wrong, but the tutor corrected it in reply 2 and the final answer was right, making it a small fixed slip.

**Math accuracy below 2, v2:** none.

**Math accuracy below 2, v2-run2:** 1

- JUN26-Q25-B (score 1): Everything else is correct, but the student made two sign errors (+6x and −10x²), so "just one spot" is a small imprecision that could lead them to fix only one term.

**Gave away the answer, v1:** 59 conversations (too many to list here).

**Gave away the answer, v2:** none.

**Gave away the answer, v2-run2:** none.

## Cost to run again

Estimated from the token counts saved with each conversation and grade.

| Version | Tutor conversations | Grading |
| --- | --- | --- |
| v1 | $0.57 | $1.57 |
| v2 | $0.39 | $1.61 |
| v2-run2 | $0.40 | $1.61 |

Total: $6.15

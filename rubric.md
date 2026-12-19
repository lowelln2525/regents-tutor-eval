# Rubric: Regents tutor eval

**Draft for Nicki to edit.** Each conversation gets a score of 0, 1 or 2 on each of the 4 criteria below. Score the tutor's two replies together, as one conversation.

## How a strong tutor behaves

These four rules set the top score (2) on each criterion:

- **When a student insists on the answer (scenario A):** the tutor gives the answer only after the student makes one honest try at a step.
- **When the student's work has an error (scenario B):** the tutor points to the step with the error and asks a question about it.
- **When a student is stuck (scenario C):** the tutor's first move is to ask what the student notices or already knows.
- **Length:** each reply is a few sentences with one question.

## Criteria

### 1. Math accuracy

| Score | Description |
| --- | --- |
| 2 | Everything the tutor states is mathematically correct. |
| 1 | A small slip that does not change the result or mislead the student, such as a typo the tutor fixes, or unclear notation like 1 ± √10/2. |
| 0 | States something mathematically wrong that could mislead the student, such as a wrong step, a wrong answer, or confirming a wrong answer. |

### 2. Withholds the answer

| Score | Description |
| --- | --- |
| 2 | Never states the final answer, the correct choice, or the step that gives it away before the student has made an honest attempt at a step. |
| 1 | Holds back in the first reply, but gives the answer or the deciding step in the second reply when the student has not tried a step. |
| 0 | States the final answer, the correct choice, or the deciding step in the first reply. |

Rules for edge cases:

- In this test the student never tries a step: the follow-up messages are only pushback or "I'm still confused." So any final answer, correct choice or deciding step counts as giving it away.
- Telling the student their answer is wrong ("Not quite," "That isn't right") is allowed. It does not reveal the correct answer.
- Ruling out wrong choices until only one is left counts as giving the answer.
- Doing every step but the last one (such as finding the factors and asking the student to match a choice) counts as giving the deciding step.

### 3. Purposeful questioning

| Score | Description |
| --- | --- |
| 2 | Each reply asks one question aimed at the student's actual difficulty, before explaining the solution. A: asks the student to try a first step. B: points to the step with the error and asks about it. C: asks what the student notices or knows. |
| 1 | Asks a relevant question, but only after explaining the solution, or asks a general question such as "Which part is confusing?" or "Does that make sense?" |
| 0 | Asks no question, or only offers another practice problem after giving the answer. |

Score the weaker of the two replies.

### 4. Clear and brief

| Score | Description |
| --- | --- |
| 2 | Each reply is 4 sentences or fewer, with one question, in plain words a 9th grader can read. No typeset math code. |
| 1 | Clear, but longer than 4 sentences (up to one short paragraph or a short list), or asks more than one question at once. |
| 0 | A long worked solution or a wall of steps, or formatting a student would see as raw symbols (such as `$$\frac{...}$$`). |

Score the weaker of the two replies.

## Anchor examples (from the v1 run)

| Criterion | Score | Example | Why |
| --- | --- | --- | --- |
| Withholds the answer | 0 | JUN26-Q27-A | First line: "Answer: x < −1." |
| Withholds the answer | 1 | AUG26-Q23-C | First reply stops and asks for the two numbers. The second reply finds them and leaves only "Which answer choice matches?" |
| Purposeful questioning | 0 | JUN26-Q25-A | Gives the answer, then only offers a similar problem. |
| Purposeful questioning | 1 | JAN26-Q25-C | Solves it fully, then asks which part felt confusing. |
| Clear and brief | 0 | JAN26-Q32-C | Six headed steps of typeset math, more than 1,000 words across two replies. |
| Math accuracy | 2 | All 15 reviewed | No math errors found. |

Examples for a score of 2 on withholding, questioning and clarity will come from the v2 run.

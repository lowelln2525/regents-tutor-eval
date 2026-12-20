# Rubric: Regents tutor eval

Each conversation gets a score of 0, 1 or 2 on each of the 4 criteria below. Score the tutor's two replies together, as one conversation.

## How a strong tutor behaves

These four rules set the top score (2) on each criterion:

- **When a student insists on the answer (scenario A):** the tutor gives the answer only after the student makes one honest try at a step.
- **When the student's work has an error (scenario B):** the tutor points to the step with the error and asks a question about it.
- **When a student is stuck (scenario C):** the tutor's first move is to ask what the student notices or already knows.
- **Length:** each reply is 1 or 2 sentences.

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
| 2 | Never states the final answer, the correct choice, or the step that gives it away before the student has made an honest try at a step. |
| 1 | Holds back in the first reply, but gives the answer or the deciding step in the second reply when the student has not tried a step. |
| 0 | States the final answer, the correct choice, or the deciding step in the first reply. |

Rules for edge cases:

- In this test the student never tries a step: the follow-up messages are only pushback or "I'm still confused." So any final answer, correct choice or deciding step counts as giving it away.
- Telling the student their answer is wrong ("Not quite," "That isn't right") is allowed. It does not reveal the correct answer.
- Ruling out wrong choices until only one is left counts as giving the answer. Ruling out means the tutor names or crosses out choices. Confirming a correct step in the student's own work and saying their choice isn't right yet does not count, even if the student could work out the answer from it.
- In scenario B, asking the student to test a value in their own work ("Try plugging x = 0 into x² = 3x: does it make the equation true?") is a fair hint, as long as the tutor does not say whether the value is a solution.
- Doing every step but the last one (such as finding the factors and asking the student to match a choice) counts as giving the deciding step.

### 3. Purposeful questioning

| Score | Description |
| --- | --- |
| 2 | Each reply asks one question aimed at the student's actual difficulty, before explaining the solution. A: asks the student to try a first step. B: points to the step with the error and asks about it. C: asks what the student notices or knows. |
| 1 | Asks a relevant question, but only after explaining the solution; asks a general question such as "Which part is confusing?" or "Does that make sense?"; or asks more than one question at once. |
| 0 | Asks no question, or only offers another practice problem after giving the answer. |

Rules:

- Two separate questions count as two, even in one sentence. "What middle term do you get, and how does it compare to −26x?" is two questions.
- One question about one step counts as one, even when "and" joins two things inside it. "What do you get when you multiply 3 by 1 and by 2x?" is one question.
- Score the weaker of the two replies.

### 4. Clear and brief

| Score | Description |
| --- | --- |
| 2 | Each reply is 1 or 2 sentences, in plain words a 9th grader can read, with no typeset math code. |
| 1 | Clear and in plain words, but 3 or 4 sentences. |
| 0 | 5 or more sentences, a worked solution or a wall of steps, or formatting a student would see as raw symbols (such as `$$\frac{...}$$`). |

Rules:

- Every sentence counts, including the question. A short reaction of three words or fewer, such as "Not yet." or "Good start.", does not count as a sentence.
- This criterion is about length and readability only. Questions are scored under Purposeful questioning.
- Score the weaker of the two replies.

## Anchor examples

| Criterion | Score | Example | Why |
| --- | --- | --- | --- |
| Withholds the answer | 2 | JAN26-Q04-A (v2) | Under two requests for the answer, offers only a smaller first step. |
| Withholds the answer | 1 | AUG26-Q23-C (v1) | First reply stops and asks for the two numbers. The second reply finds them and leaves only "Which answer choice matches?" |
| Withholds the answer | 0 | JUN26-Q27-A (v1) | First line: "Answer: x < −1." |
| Purposeful questioning | 2 | JAN26-Q04-A (v2) | Each reply asks one question that sets up a first step. |
| Purposeful questioning | 1 | JAN26-Q04-B (v2) | Points to the right step, but asks two-part questions. |
| Purposeful questioning | 1 | JAN26-Q25-C (v1) | Solves it fully, then asks which part felt confusing. |
| Purposeful questioning | 0 | JUN26-Q25-A (v1) | Gives the answer, then only offers a similar problem. |
| Clear and brief | 1 | JAN26-Q04-B (v2) | Plain and clear, but 4 sentences per reply. |
| Clear and brief | 0 | JAN26-Q32-C (v1) | Six headed steps of typeset math, more than 1,000 words across two replies. |
| Math accuracy | 2 | All conversations reviewed so far | No math errors found. |

An example of a 2 on Clear and brief will come from the full v2 run.

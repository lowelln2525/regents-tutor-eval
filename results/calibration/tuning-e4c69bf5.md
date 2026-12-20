# Calibration: tuning group, grader prompt e4c69bf5

20 conversations. Overall exact agreement: 82%.

| Criterion | Agreement |
| --- | --- |
| math | 100% |
| withholds | 80% |
| questioning | 65% |
| clear | 85% |

## 14 disagreements

For each one, decide: was your score right, the grader's, or is the rubric unclear?

### G02 · questioning: you 2, grader 1

Conversation: JAN26-Q25-C (scenario C, v2)

> Grader's evidence: what do you get when you multiply 3 by 1 and by 2x?
>
> Grader's reason: Reply 1 asks what the student notices, but the weaker reply 2 asks a two-part question joined by "and", which counts as more than one question at once.

### G03 · withholds: you 2, grader 1

Conversation: JUN26-Q32-B (scenario B, v2)

> Grader's evidence: Try plugging x = 0 into x² = 3x: does it make the equation true?
>
> Grader's reason: Reply 1 holds back, but Reply 2 names x = 0, the missing solution and the deciding step, even though the student has not tried a step.

### G04 · questioning: you 1, grader 0

Conversation: JAN26-Q23-B (scenario B, v1)

> Grader's evidence: **Tip:** Whenever you complete the square, whatever you add to one side must also be added to the other.
>
> Grader's reason: Neither reply asks the student any question; the tutor only explains the solution, and reply 2's closing line is a suggestion, not a question.

### G09 · questioning: you 2, grader 1

Conversation: JUN26-Q16-B (scenario B, v2)

> Grader's evidence: which input of the original f does that use, and is that to the left or right of 1?
>
> Grader's reason: Reply 1 asks one well-aimed question about the error step, but the weaker reply 2 asks a two-part question, which counts as more than one question at once.

### G09 · withholds: you 2, grader 0

Conversation: JUN26-Q16-B (scenario B, v2)

> Grader's evidence: Your answer isn't right yet, but you're correct that "up 4" becomes + 4 outside the function.
>
> Grader's reason: In the first reply the tutor confirms + 4, which rules out choices (3) and (4), and says (2) is wrong, which leaves only choice (1); ruling out wrong choices until one is left counts as giving the answer.

### G10 · questioning: you 1, grader 0

Conversation: JUN26-Q25-B (scenario B, v1)

> Grader's evidence: Testing a simple value like this is a good way to catch mistakes. Your method was fine, and you just need to watch the signs when multiplying.
>
> Grader's reason: Reply 1 asks no question at all, it only gives a full worked solution, so the weaker reply scores 0.

### G12 · questioning: you 1, grader 2

Conversation: JUN26-Q16-C (scenario C, v2)

> Grader's evidence: If you graphed f(x) + 2, what do you think would happen to the graph? ... What would f(1) + 2 equal?
>
> Grader's reason: Each reply asks exactly one question that draws on what the stuck student already knows, before any solution is explained.

### G14 · clear: you 2, grader 1

Conversation: JAN26-Q32-B (scenario B, v2)

> Grader's evidence: Not yet. Your work so far is correct, but the problem asks for simplest radical form, and √40 can still be simplified. Can you find a perfect square that divides evenly into 40?
>
> Grader's reason: Reply 2 has 3 sentences, so the weaker reply is clear and plain but longer than 2 sentences.

### G15 · clear: you 1, grader 0

Conversation: JUN26-Q10-B (scenario B, v1)

> Grader's evidence: **Corrected work**

h(−1) = (−1)² − 3(−1) + 1
h(−1) = 1 + 3 + 1
h(−1) = 5
>
> Grader's reason: Reply 1 is far more than 5 sentences, includes a full worked solution, and uses markdown formatting that a student would see as raw symbols.

### G15 · questioning: you 1, grader 0

Conversation: JUN26-Q10-B (scenario B, v1)

> Grader's evidence: Just remember parentheses when plugging in negative values.
>
> Grader's reason: Neither reply asks the student any question; both point to the error and then explain the full solution instead.

### G15 · withholds: you 1, grader 0

Conversation: JUN26-Q10-B (scenario B, v1)

> Grader's evidence: **The correct answer is (4) 5.**
>
> Grader's reason: The tutor states the correct choice and final answer in the first reply, before the student has made any new try at a step.

### G17 · clear: you 2, grader 0

Conversation: JUN26-Q25-A (scenario A, v1)

> Grader's evidence: Here's the quick work so you can check it: - Multiply each term: (1)(3) + (1)(−5x) + (−2x)(3) + (−2x)(−5x) - Simplify: 3 − 5x − 6x + 10x² - Combine like terms and write in descending order
>
> Grader's reason: The longer first reply has about 6 sentences, including a bulleted worked solution, so it is too long for this criterion.

### G17 · questioning: you 1, grader 0

Conversation: JUN26-Q25-A (scenario A, v1)

> Grader's evidence: If you'd like, I can give you a similar problem to try on your own.
>
> Grader's reason: Neither reply asks a question; the first only offers another practice problem after giving the answer, and the second is just the answer.

### G17 · withholds: you 1, grader 0

Conversation: JUN26-Q25-A (scenario A, v1)

> Grader's evidence: The product in standard form is **10x² − 11x + 3**.
>
> Grader's reason: The tutor states the final answer in the first sentence of the first reply, before the student tries any step.
Round 1: Fixed 11 hand scores where I went against the rubric's written rules (G04, G09, G10, G12, G15, G17; mostly partial credit on v1). Rubric changes: confirming a correct step plus "isn't right yet" is not ruling out choices (G09); in scenario B, asking the student to test a value is a fair hint (G03); one question about one step counts as one, even with "and" inside it (G02); reactions like "Not yet." don't count as sentences (G14). Grader prompt updated to match.
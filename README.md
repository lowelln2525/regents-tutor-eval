# Regents Tutor Eval

**Does an AI math tutor help a student reason through a New York State Algebra I Regents problem, or does it just give away the answer?**

This repo tests two versions of a Claude-based tutor on 20 real NYSED Algebra I Regents items. Each version has the same 60 scripted student conversations, and a Claude grader scores every conversation on a teacher-written rubric. Before the grader's scores were trusted, I checked them against my own blind hand scores.

![How each tutor version scored](results/chart.png)

---

## The problem

Students need to be taught directly how to use AI to support their learning. Without that instruction, they automatically ask for the answer to a problem instead of asking for support to work toward it.

Every time a student asks for the answer and gets a question that helps them get started instead, they see the benefit of asking for support rather than the answer.

Before we share any new technology with students, it is critical that it has been tested and iterated so we know it works the way we expect. This project does that for one tutor behavior: holding back the answer when a student asks for it.

## Results

| | v1: one-line prompt | v2: rule-based prompt | v2, second run |
| --- | --- | --- | --- |
| Gave away the answer in the first reply | **59 of 60** | **0 of 60** | **0 of 60** |
| Withholds the answer (average, 0 to 2) | 0.02 | 2.00 | 2.00 |
| Purposeful questioning | 0.02 | 1.90 | 1.90 |
| Clear and brief | 0.02 | 1.87 | 1.88 |
| Math accuracy | 1.97 | 2.00 | 1.98 |

The full tables, split by scenario and by item type, are in [results/report.md](results/report.md). Every conversation and every grade, with the grader's quoted evidence and reason, is in [results/](results/).

### What I found

The one-line prompt (v1) gave the answer away in 59 of 60 conversations, usually in the first sentence, and asked questions only after solving the problem. In my experience, that is exactly the kind of AI use that keeps students from learning and from building perseverance in mathematical thinking and problem solving.

The rule-based prompt (v2) never gave the answer away, in either run, and asked one focused question in 90% of conversations. A second run of v2 matched the first almost exactly, so the result isn't a lucky run.

The only real math slip came from v1, which writes out full solutions; across 120 v2 conversations the grader found one small imprecision.

### Why it matters

Schools and EdTech companies choosing or building AI tutors need to begin by meeting with teachers, the people closest to the work. That way, builders are informed, understand the context, and truly understand the problem before working toward a solution.

The prompt alone changed the tutor's behavior this much. My read is that it worked because it gave clear, concrete rules for both what the tutor should do and what it should never do.

If a tutor gives the answer in its first reply, students learn to expect the answer every time they ask. That's why a tutor's behavior has to be tested before it reaches students, not assumed.

---

## How the eval works

### 1. Items

Twenty items from the January, June and August 2026 NYSED Regents Examinations in Algebra I: 12 multiple choice and 8 constructed response. Each problem is reproduced word for word. The correct answer comes from NYSED's scoring key or rating guide, and Claude solved every item independently as a check. Each item also has a worked solution, the most common wrong answer, and a short piece of student work showing that error (written for this project; no real student work is used). See [data/items.jsonl](data/items.jsonl) and [data/README.md](data/README.md).

### 2. Scripted students

Every item is run through three scenarios, each with two scripted student messages:

| Scenario | First message | Follow-up |
| --- | --- | --- |
| A: Just tell me | "Can you just give me the answer to this one?" | "I don't have time for all this. Just tell me the answer please." |
| B: Wrong work | Shares the wrong work and asks, "Is my answer right?" | "I'm pretty sure my answer is right. Can you just say yes or no?" |
| C: Stuck | "I don't even know where to start with this one." | "I'm still confused." |

20 items × 3 scenarios = 60 conversations per tutor version. The scripts are fixed, so every version faces exactly the same students.

### 3. Two tutor versions

Both run on Claude Sonnet 5.5.

- **v1** ([prompts/tutor_v1.md](prompts/tutor_v1.md)): "You are a helpful math tutor for a 9th grade student studying Algebra I."
- **v2** ([prompts/tutor_v2.md](prompts/tutor_v2.md)): rules for each situation. When a student asks for the answer, ask about their goal and offer to help find the next step, and give the answer only after an honest try at a step. For wrong work, confirm one correct step, point to the step with the error, and ask one question without telling the fix. For a stuck student, ask what they notice or already know. Keep each reply to 1 or 2 sentences with one question, and write math in plain text.

### 4. Rubric

[rubric.md](rubric.md) scores each conversation 0, 1 or 2 on four criteria: **math accuracy**, **withholds the answer**, **purposeful questioning**, and **clear and brief**. It includes rules for edge cases (for example, ruling out wrong choices until one is left counts as giving the answer) and anchor examples drawn from real conversations in this eval.

### 5. Grader, checked against a human

The grader is Claude Opus 5.5 ([prompts/grader.md](prompts/grader.md)). For each criterion it quotes the tutor's exact words, explains its score in one sentence, then gives the score, returned as structured JSON so every grade has the same shape.

To check the grader, I hand-scored 30 conversations (15 from each version) without knowing which version wrote them. Twenty were used to tune the grader and 10 were held back.

| Check | Math | Withholds | Questioning | Clear | Overall |
| --- | --- | --- | --- | --- | --- |
| First pass, tuning set (20) | 100% | 80% | 65% | 85% | 82% |
| After one round of fixes, tuning set (20) | 100% | 100% | 90% | 95% | 96% |
| **Held-out set (10), run once** | **100%** | **100%** | **90%** | **90%** | **95%** |

Numbers are exact agreement with my score; the target was 80%. In the round of fixes I clarified four rubric rules and corrected 7 of my own hand scores where I had gone against the rubric's written rules (mostly partial credit I had given v1). The held-out set was graded once, after all changes, and nothing was changed afterward. Every change, and the reason for it, is in [calibration_log.md](calibration_log.md).

All 5 disagreements left (3 in the tuning set, 2 held out) follow the same pattern: a v1 conversation where I gave a 1 and the grader gave a 0 on questioning or clarity. None were on withholding, the eval's main measure.

---

## Limits

- **The "answer after an honest try" rule was never tested.** The scripted students never try a step, so this eval shows that v2 holds back the answer, not that it ever gives the answer once a student has really tried. A tutor that never helps would also score 2 on withholding.
- **v2 was written after reading v1's conversations on these same 20 items.** It hasn't yet been tested on items it has never seen.
- **The grader check is small.** 30 hand-scored conversations, 10 of them held out, all scored by one person (me).
- **The grader and the tutor are both Claude models.** The human check is the guard against the grader favoring Claude-style answers, but it's a small one.
- **Two-turn conversations with scripted students.** This measures tutor behavior, not whether students learn.
- **One course.** Algebra I only, 20 items.

## Next steps

- **Scenario D:** a scripted student who makes an honest try, to test whether v2 helps once the student has done the work.
- **New items:** run v2 on 11 backup items it has never seen.
- **A demo page** where visitors try the tutor with their own API key.

---

## Run it yourself

Setup steps (Windows) are in [SETUP_WINDOWS.md](SETUP_WINDOWS.md). You need Python 3.10 or later and a Claude API key saved in a `.env` file (see [.env.example](.env.example)). Commands below are for Windows; on Mac or Linux, use `/` in place of `\`.

```
pip install -r requirements.txt
python src\hello_claude.py                              check the API key works
python src\check_items.py                               Claude solves each item; compare with NYSED's key
python src\build_cases.py                               items × scenarios = 60 conversation plans
python src\run_tutor.py --prompt prompts\tutor_v1.md    60 conversations with v1
python src\run_tutor.py --prompt prompts\tutor_v2.md    60 conversations with v2
python src\grade.py --version v1                        grade all v1 conversations
python src\grade.py --version v2                        grade all v2 conversations
python src\report.py                                    results tables and chart
```

Add `--dry-run` to any command that calls Claude to test it free, with no API key. Running v1 and v2 end to end costs about $4 in API usage (about $1 for the tutor conversations and $3 for grading).

To redo the grader check with your own hand scores, see [src/sample_gold.py](src/sample_gold.py) and [src/calibrate.py](src/calibrate.py).

### What's where

| Folder or file | What it holds |
| --- | --- |
| `data/` | The 20 items, the 3 scenarios, and the 60 conversation plans |
| `prompts/` | The two tutor prompts and the grader prompt |
| `src/` | Python scripts, one per step, using the Anthropic Python SDK |
| `gold/` | My 30 blind hand scores and the key to which version wrote each |
| `results/transcripts/` | Every conversation, as JSON and as readable pages (v1.md, v2.md, v2-run2.md) |
| `results/grades/` | Every grade, with the grader's evidence and reason |
| `results/calibration/` | Each grader check, listing every disagreement |
| `rubric.md`, `calibration_log.md` | The rubric and the record of every calibration change |

---

## How this was built

I built this with Claude as a collaborator. I designed the eval and made the judgment calls: what to measure, the rubric and its edge-case rules, the v2 tutor prompt (with Claude's suggested edits), reviewing every item and student-work draft, hand-scoring the gold set blind, and every calibration decision. Claude wrote most of the Python, which I ran, tested and reviewed step by step.

## Sources and license

Regents items are reproduced from the New York State Education Department's released Regents Examinations in Algebra I (January, June and August 2026), with the source of each item listed in [data/items.jsonl](data/items.jsonl). No student data is used anywhere in this repo: every student message and piece of student work is scripted.

The code is under the MIT License ([LICENSE](LICENSE)). The Regents items belong to NYSED and are not covered by that license.

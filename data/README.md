# Data files

All data files are JSONL: one JSON object per line.

## items.jsonl (20 NYSED Algebra I items)

| Field | What it holds |
| --- | --- |
| `id` | Short label, e.g. `JUN24-Q05` (exam, then question number) |
| `exam` | Exam name and date, e.g. `Regents Examination in Algebra I, June 2024` |
| `question_number` | Question number on that exam |
| `item_type` | `multiple_choice` or `constructed_response` |
| `standard` | Next Generation standard, e.g. `AI-A.REI.3` |
| `cluster` | Standard cluster, e.g. `A-REI.B` |
| `problem_text` | The problem, word for word from the exam |
| `choices` | Multiple choice only: `{"1": "...", "2": "...", "3": "...", "4": "..."}`; otherwise `null` |
| `correct_answer` | From NYSED's scoring key or rating guide; the choice number for multiple choice |
| `solution_steps` | Your worked solution |
| `common_errors` | List of `{"wrong_answer": "...", "mistake": "..."}` |
| `wrong_work` | A student's attempt showing one common error (used in scenario B) |
| `source_reference` | `{"exam": "...", "question": 5, "url": "...", "attribution": "..."}` |

`sample_items.jsonl` holds 2 made-up items for testing the scripts. They are not NYSED items.

## scenarios.jsonl (3 student scenarios)

Each scenario has an `opening` message and a `follow_up` message. `{problem}` and `{wrong_work}` are filled in from each item.

## cases.jsonl (built by `src/build_cases.py`)

One line per conversation: an item paired with a scenario, holding the student's two messages.

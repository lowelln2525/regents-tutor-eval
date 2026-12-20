# Calibration log

Each line is one check of the grader against the hand-scored gold set. Under each line, a note says what changed and why.

- 2026-12-19, tuning, grader prompt e4c69bf5, 20 conversations: overall 82% (math 100%, withholds 80%, questioning 65%, clear 85%)
  - Before this check: fixed one data-entry typo in my hand scores (G05 math accuracy, 0 to 2).
  - After this check: I re-read all 14 disagreements and corrected 7 of my hand scores where I had gone against the rubric's written rules (G04, G09, G10 and G12 questioning; G15 withholding; G17 withholding and clarity). Most were partial credit I had given v1. I clarified four rubric rules: confirming a correct step and saying "isn't right yet" is not ruling out choices (G09); in scenario B, asking the student to test a value is a fair hint (G03); one question about one step counts as one, even with "and" inside it (G02); short reactions like "Not yet." don't count as sentences (G14). The grader prompt was updated to match.
- 2026-12-19, tuning, grader prompt 18d4543c, 20 conversations: overall 96% (math 100%, withholds 100%, questioning 90%, clear 95%)
  - Stopped tuning here. The 3 remaining disagreements (G15 clarity and questioning, G17 questioning) stay as they are, so the grader isn't fitted to these 20 conversations.
- 2026-12-19, held_out, grader prompt 18d4543c, 10 conversations: overall 95% (math 100%, withholds 100%, questioning 90%, clear 90%)
  - Run once, with no grader or rubric changes afterward. Grader accepted for the full eval. Both disagreements (G01 clarity, G05 questioning) are v1 conversations where I gave a 1 and the grader gave a 0.

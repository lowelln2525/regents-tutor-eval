"""Phase 7: compare the automated grader's scores with your hand scores.

Run after grading the tuning group:     python src\\calibrate.py
Run once at the end, for the held-out:  python src\\calibrate.py --group held_out

Prints how often the grader matched you on each criterion, and writes every
disagreement to results/calibration/<group>-<grader prompt ID>.md so you can decide
who was right. Each run also adds a line to calibration_log.md. Add a note under
that line saying what you changed and why.
"""

import argparse
import csv
import json
from datetime import date

import common
import config
from grade import CRITERIA, SHORT_NAMES, grader_prompt


def read_csv(path) -> list[dict]:
    """Read a CSV saved by this project or by Excel (which may change the encoding)."""
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with path.open(encoding=encoding, newline="") as file:
                return list(csv.DictReader(file))
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"Couldn't read {path}. Save it from Excel as 'CSV UTF-8' and try again.")


def read_hand_scores() -> dict[str, dict]:
    """Your scores, checked: every criterion must be 0, 1 or 2."""
    path = config.GOLD_DIR / "gold_scores.csv"
    if not path.exists():
        raise SystemExit("No gold_scores.csv found. Run src\\sample_gold.py, then score the conversations.")
    scores, problems = {}, []
    for row in read_csv(path):
        values = {name: (row.get(name) or "").strip() for name in CRITERIA}
        if not any(values.values()):
            continue  # not scored yet
        bad = [name for name, value in values.items() if value not in {"0", "1", "2"}]
        if bad:
            problems.append(f"{row['gold_id']}: {', '.join(bad)}")
            continue
        scores[row["gold_id"]] = {name: int(value) for name, value in values.items()}
    if problems:
        raise SystemExit("These scores aren't 0, 1 or 2. Fix them in gold_scores.csv:\n  "
                         + "\n  ".join(problems))
    return scores


def main() -> None:
    parser = argparse.ArgumentParser(description="Check the grader against your hand scores.")
    parser.add_argument("--group", choices=["tuning", "held_out"], default="tuning")
    parser.add_argument("--dry-run", action="store_true", help="compare against stand-in grades")
    args = parser.parse_args()

    _, prompt_id = grader_prompt()
    hand = read_hand_scores()
    key = [row for row in read_csv(config.GOLD_DIR / "gold_set.csv") if row["group"] == args.group]

    pairs, missing, stale = [], [], []
    for row in key:
        if row["gold_id"] not in hand:
            missing.append(f"{row['gold_id']} (not hand-scored yet)")
            continue
        folder = row["version"] + ("-dryrun" if args.dry_run else "")
        grade_path = config.GRADES_DIR / folder / f"{row['case_id']}.json"
        if not grade_path.exists():
            missing.append(f"{row['gold_id']} (not graded yet)")
            continue
        grade = json.loads(grade_path.read_text(encoding="utf-8"))
        if grade.get("grader_prompt_id") != prompt_id:
            stale.append(row["gold_id"])
            continue
        pairs.append((row, hand[row["gold_id"]], grade))

    if stale:
        raise SystemExit(f"{len(stale)} were graded with an older grader prompt or rubric. "
                         f"Run: python src\\grade.py --gold {args.group}")
    if not pairs:
        raise SystemExit("Nothing to compare yet:\n  " + "\n  ".join(missing))

    # Agreement per criterion
    agreement, disagreements = {}, []
    for name in CRITERIA:
        matches = 0
        for row, mine, grade in pairs:
            theirs = grade["scores"][name]
            if mine[name] == theirs["score"]:
                matches += 1
            else:
                disagreements.append((row, name, mine[name], theirs))
        agreement[name] = matches / len(pairs)
    overall = sum(agreement.values()) / len(CRITERIA)

    print(f"Grader prompt {prompt_id}, {args.group} group: {len(pairs)} conversations compared.")
    if missing:
        print(f"Left out {len(missing)}: {', '.join(missing)}")
    for name in CRITERIA:
        print(f"  {SHORT_NAMES[name]:<12} {agreement[name]:.0%} exact agreement")
    target = config.AGREEMENT_TARGET
    print(f"  {'overall':<12} {overall:.0%}  (target {target:.0%}: "
          f"{'met' if overall >= target else 'not met yet'})")

    # Every disagreement, written out so you can decide who was right
    report = [f"# Calibration: {args.group} group, grader prompt {prompt_id}", "",
              f"{len(pairs)} conversations. Overall exact agreement: {overall:.0%}.", "",
              "| Criterion | Agreement |", "| --- | --- |"]
    report += [f"| {SHORT_NAMES[name]} | {agreement[name]:.0%} |" for name in CRITERIA]
    report += ["", f"## {len(disagreements)} disagreements", "",
               "For each one, decide: was your score right, the grader's, or is the rubric unclear?", ""]
    for row, name, mine, theirs in sorted(disagreements, key=lambda d: (d[0]["gold_id"], d[1])):
        report += [f"### {row['gold_id']} · {SHORT_NAMES[name]}: you {mine}, grader {theirs['score']}", "",
                   f"Conversation: {row['case_id']} (scenario {row['scenario_id']}, {row['version']})", "",
                   f"> Grader's evidence: {theirs['evidence']}", ">",
                   f"> Grader's reason: {theirs['reason']}", ""]
    out_dir = config.RESULTS_DIR / "calibration"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.group}-{prompt_id}{'-dryrun' if args.dry_run else ''}.md"
    out_path.write_text("\n".join(report), encoding="utf-8")
    print(f"\n{len(disagreements)} disagreements written to {out_path}")

    # One line in the log for each real check
    if not args.dry_run:
        log = config.CALIBRATION_LOG
        if not log.exists():
            log.write_text("# Calibration log\n\nEach line is one check of the grader against the "
                           "hand-scored gold set. Under each line, note what you changed and why.\n\n",
                           encoding="utf-8")
        parts = ", ".join(f"{SHORT_NAMES[name]} {agreement[name]:.0%}" for name in CRITERIA)
        existing = log.read_text(encoding="utf-8")
        with log.open("a", encoding="utf-8") as file:
            if existing and not existing.endswith("\n"):
                file.write("\n")  # a note typed above may not end with a line break
            file.write(f"- {date.today().isoformat()}, {args.group}, grader prompt {prompt_id}, "
                       f"{len(pairs)} conversations: overall {overall:.0%} ({parts})\n")
        print(f"Added a line to {log.name}. Add a note under it saying what you change next.")


if __name__ == "__main__":
    main()

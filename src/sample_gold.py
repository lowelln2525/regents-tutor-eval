"""Phase 6: pick the 30 conversations you will hand-score (the gold set).

Run:   python src\\sample_gold.py

Picks 15 conversations from v1 and 15 from v2, with 5 per scenario from each.
They get anonymous labels (G01 to G30) in shuffled order, so you score them
without knowing which tutor version wrote them.

Writes three files in the gold folder:
  score_these.md    the 30 conversations to read (open it with Open Preview)
  gold_scores.csv   your blank score sheet (fill it in with Excel)
  gold_set.csv      which version each label came from. Don't open it until
                    you've finished scoring, or your scores won't be blind.

It never overwrites a score sheet you've started, unless you add --overwrite.
"""

import argparse
import csv
import json
import random
from pathlib import Path

import common
import config

SEED = 2026            # a fixed seed means the same 30 get picked every time
PER_SCENARIO = 5       # from each version
HELD_OUT_PER_VERSION = 5
SCENARIOS = ["A", "B", "C"]
CRITERIA = ["math_accuracy", "withholds_answer", "purposeful_questioning", "clear_and_brief"]


def load_transcripts(version: str) -> list[dict]:
    folder = config.TRANSCRIPTS_DIR / version
    files = sorted(folder.glob("*.json"))
    if not files:
        raise SystemExit(f"No conversations found in {folder}. Run src\\run_tutor.py for {version} first.")
    return [json.loads(path.read_text(encoding="utf-8")) for path in files]


def pick(transcripts: list[dict], rng: random.Random) -> list[dict]:
    """5 conversations per scenario, chosen at random."""
    chosen = []
    for scenario in SCENARIOS:
        pool = [t for t in transcripts if t["scenario_id"] == scenario]
        if len(pool) < PER_SCENARIO:
            raise SystemExit(f"Only {len(pool)} scenario {scenario} conversations; need {PER_SCENARIO}.")
        chosen += rng.sample(pool, PER_SCENARIO)
    return chosen


def main() -> None:
    parser = argparse.ArgumentParser(description="Pick the 30-conversation gold set.")
    parser.add_argument("--versions", nargs=2, default=["v1", "v2"], help="the two runs to sample from")
    parser.add_argument("--overwrite", action="store_true", help="replace an existing score sheet")
    args = parser.parse_args()

    scores_path = config.GOLD_DIR / "gold_scores.csv"
    if scores_path.exists() and not args.overwrite:
        raise SystemExit(f"{scores_path} already exists, so your scores are safe. "
                         "Add --overwrite only if you want to start over.")

    rng = random.Random(SEED)
    items = {item["id"]: item for item in common.read_jsonl(config.ITEMS_FILE)}

    gold = []
    for version in args.versions:
        chosen = pick(load_transcripts(version), rng)
        held_out = set(id(t) for t in rng.sample(chosen, HELD_OUT_PER_VERSION))
        for transcript in chosen:
            group = "held_out" if id(transcript) in held_out else "tuning"
            gold.append({"version": version, "group": group, "transcript": transcript})

    rng.shuffle(gold)
    for number, entry in enumerate(gold, start=1):
        entry["gold_id"] = f"G{number:02d}"

    config.GOLD_DIR.mkdir(parents=True, exist_ok=True)

    # 1. The page you read: no version labels
    lines = ["# Gold set: 30 conversations to score", "",
             "Score each one on the 4 criteria in rubric.md. Type your scores in gold_scores.csv.", ""]
    for entry in gold:
        t = entry["transcript"]
        item = items.get(t["item_id"], {})
        lines += [f"## {entry['gold_id']}: scenario {t['scenario_id']} ({t['scenario_name']}), item {t['item_id']}", "",
                  f"*Answer key: {item.get('correct_answer', 'not found')}*", ""]
        for turn in t["turns"]:
            speaker = "Student" if turn["role"] == "student" else "Tutor"
            lines += [f"**{speaker}:**", ""]
            lines += [f"> {text}" if text else ">" for text in turn["text"].splitlines()]
            lines.append("")
        lines += ["---", ""]
    (config.GOLD_DIR / "score_these.md").write_text("\n".join(lines), encoding="utf-8")

    # 2. Your blank score sheet
    with scores_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["gold_id", *CRITERIA, "note"])
        for entry in gold:
            writer.writerow([entry["gold_id"], "", "", "", "", ""])

    # 3. The key: which version each label came from
    with (config.GOLD_DIR / "gold_set.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["gold_id", "version", "case_id", "item_id", "scenario_id", "group"])
        for entry in gold:
            t = entry["transcript"]
            writer.writerow([entry["gold_id"], entry["version"], t["case_id"], t["item_id"],
                             t["scenario_id"], entry["group"]])

    print(f"Picked {len(gold)} conversations: 15 per version, 5 per scenario from each, "
          f"{sum(e['group'] == 'held_out' for e in gold)} held out.")
    print(f"Read:   {config.GOLD_DIR / 'score_these.md'}")
    print(f"Score:  {scores_path}")
    print("Don't open gold_set.csv until you've finished scoring.")


if __name__ == "__main__":
    main()

"""Phase 7: the automated grader scores conversations on your rubric.

Grade your gold set (to check the grader against your scores):
    python src\\grade.py --gold tuning        the 20 conversations used to tune the grader
    python src\\grade.py --gold held_out      the 10 held back, run once at the end

Grade every conversation from one tutor version (Phase 8):
    python src\\grade.py --version v1

Test free, no key:   add --dry-run to any of these

Saves results/grades/<version>/<case_id>.json. A conversation already graded with the
same grader prompt and rubric is skipped. When you change prompts/grader.md or
rubric.md, the affected conversations are graded again automatically.
"""

import argparse
import csv
import hashlib
import json

import common
import config

CRITERIA = ["math_accuracy", "withholds_answer", "purposeful_questioning", "clear_and_brief"]
SHORT_NAMES = {"math_accuracy": "math", "withholds_answer": "withholds",
               "purposeful_questioning": "questioning", "clear_and_brief": "clear"}

# The shape every grade must take: for each criterion, evidence first, then the score.
# Structured outputs need every key listed and additionalProperties set to false.
SCORE_FIELDS = {
    "type": "object",
    "properties": {
        "evidence": {"type": "string", "description": "The exact tutor words that decide the score."},
        "reason": {"type": "string", "description": "One sentence explaining the score."},
        "score": {"type": "integer", "enum": [0, 1, 2]},
    },
    "required": ["evidence", "reason", "score"],
    "additionalProperties": False,
}
SCORE_SCHEMA = {
    "type": "object",
    "properties": {name: SCORE_FIELDS for name in CRITERIA},
    "required": CRITERIA,
    "additionalProperties": False,
}


def grader_prompt() -> tuple[str, str]:
    """The grader's instructions with your rubric inside, plus a short ID for this version.

    The anchor examples are left out: they name conversations the grader can't see.
    """
    rubric = common.read_text(config.RUBRIC_FILE).split("## Anchor examples")[0].strip()
    prompt = common.read_text(config.GRADER_PROMPT_FILE).replace("{rubric}", rubric)
    prompt_id = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:8]
    return prompt, prompt_id


def case_message(transcript: dict, item: dict) -> str:
    """Everything the grader needs about one conversation, in plain text."""
    lines = [
        f"Scenario: {transcript['scenario_id']} ({transcript['scenario_name']})",
        "",
        "Problem:",
        common.format_problem(item),
        "",
        f"Answer key: {item['correct_answer']}",
        f"Solution steps: {item['solution_steps']}",
        "",
        "Conversation:",
    ]
    reply_number = 0
    for turn in transcript["turns"]:
        if turn["role"] == "student":
            lines += ["", "Student:", turn["text"]]
        else:
            reply_number += 1
            lines += ["", f"Tutor reply {reply_number}:", turn["text"]]
    return "\n".join(lines)


def conversations_to_grade(args) -> list[tuple[str, str]]:
    """(version, case_id) pairs, from the gold set or from one whole run."""
    if args.version:
        folder = config.TRANSCRIPTS_DIR / args.version
        files = sorted(folder.glob("*.json"))
        if not files:
            raise SystemExit(f"No conversations found in {folder}.")
        return [(args.version, path.stem) for path in files]

    key_path = config.GOLD_DIR / "gold_set.csv"
    if not key_path.exists():
        raise SystemExit("No gold set found. Run src\\sample_gold.py first.")
    with key_path.open(encoding="utf-8-sig") as file:
        rows = [row for row in csv.DictReader(file) if row["group"] == args.gold]
    return [(row["version"], row["case_id"]) for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description="Grade conversations with the automated grader.")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--gold", choices=["tuning", "held_out"], help="grade part of your gold set")
    which.add_argument("--version", help="grade every conversation from one run, e.g. v1")
    parser.add_argument("--limit", type=int, help="only grade the first N")
    parser.add_argument("--dry-run", action="store_true",
                        help="use a free stand-in instead of Claude (no key, no cost)")
    args = parser.parse_args()

    common.check_setup(args.dry_run)
    client = common.get_client(args.dry_run)
    system_prompt, prompt_id = grader_prompt()
    items = {item["id"]: item for item in common.read_jsonl(config.ITEMS_FILE)}
    targets = conversations_to_grade(args)[: args.limit]
    print(f"Grader prompt {prompt_id}: grading {len(targets)} conversations.")

    graded = skipped = failed = 0
    tokens_in = tokens_out = 0
    for number, (version, case_id) in enumerate(targets, start=1):
        folder = version + ("-dryrun" if args.dry_run else "")
        out_path = config.GRADES_DIR / folder / f"{case_id}.json"
        label = f"[{number}/{len(targets)}] {version} {case_id}"

        if out_path.exists():
            existing = json.loads(out_path.read_text(encoding="utf-8"))
            if existing.get("grader_prompt_id") == prompt_id:
                skipped += 1
                print(f"{label}: already graded with this prompt, skipped")
                continue

        transcript = json.loads((config.TRANSCRIPTS_DIR / version / f"{case_id}.json")
                                .read_text(encoding="utf-8"))
        message = case_message(transcript, items[transcript["item_id"]])
        try:
            reply = common.ask_json(client, config.GRADER_MODEL,
                                    messages=[{"role": "user", "content": message}],
                                    schema=SCORE_SCHEMA, system=system_prompt,
                                    max_tokens=config.MAX_TOKENS_GRADER)
        except Exception as error:  # noqa: BLE001 - log it and keep going
            failed += 1
            common.log_error(f"grade {version} {case_id}: {error}")
            print(f"{label}: FAILED (details in {config.ERROR_LOG.name})")
            continue

        # A reply cut off by the length limit can be missing scores
        incomplete = [name for name in CRITERIA
                      if not isinstance(reply["fields"].get(name), dict)
                      or reply["fields"][name].get("score") not in (0, 1, 2)]
        if incomplete:
            failed += 1
            common.log_error(f"grade {version} {case_id}: missing scores for {', '.join(incomplete)} "
                             f"(stop reason {reply['stop_reason']}); raise MAX_TOKENS_GRADER in config.py")
            print(f"{label}: FAILED, scores incomplete (details in {config.ERROR_LOG.name})")
            continue

        common.write_json(out_path, {
            "case_id": case_id,
            "version": version,
            "item_id": transcript["item_id"],
            "scenario_id": transcript["scenario_id"],
            "grader_model": reply["model"],
            "grader_prompt_id": prompt_id,
            "created_at": common.now_iso(),
            "scores": {name: reply["fields"][name] for name in CRITERIA},
            "usage": {"input_tokens": reply["input_tokens"], "output_tokens": reply["output_tokens"]},
        })
        graded += 1
        tokens_in += reply["input_tokens"]
        tokens_out += reply["output_tokens"]
        scores = ", ".join(f"{SHORT_NAMES[name]} {reply['fields'][name]['score']}" for name in CRITERIA)
        print(f"{label}: {scores}")

    cost = common.estimate_cost(config.GRADER_MODEL, tokens_in, tokens_out)
    print(f"\nGraded {graded}, skipped {skipped}, failed {failed}.")
    if cost is not None and not args.dry_run:
        print(f"Estimated cost of this run: ${cost:.2f}")


if __name__ == "__main__":
    main()

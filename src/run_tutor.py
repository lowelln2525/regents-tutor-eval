"""Phase 4: run every case through a tutor prompt and save each conversation.

Run v1 with Claude:   python src\\run_tutor.py --prompt prompts\\tutor_v1.md
Try 3 cases first:    python src\\run_tutor.py --prompt prompts\\tutor_v1.md --limit 3
Test free, no key:    python src\\run_tutor.py --prompt prompts\\tutor_v1.md --dry-run

Saves results/transcripts/<version>/<case_id>.json. Cases already saved are skipped,
so if a run stops partway, run the same command again and it picks up where it left off.
Add --overwrite to redo them.
"""

import argparse
from pathlib import Path

import common
import config


def version_from_prompt(prompt_path: Path) -> str:
    """prompts/tutor_v1.md -> 'v1'"""
    return prompt_path.stem.replace("tutor_", "")


def run_case(client, case: dict, system_prompt: str) -> dict:
    """Play the student's scripted turns and collect the tutor's replies."""
    messages, turns = [], []
    tokens_in = tokens_out = 0
    model_used = config.TUTOR_MODEL
    for student_text in case["student_turns"]:
        messages.append({"role": "user", "content": student_text})
        reply = common.ask(client, config.TUTOR_MODEL, messages,
                           system=system_prompt, max_tokens=config.MAX_TOKENS_TUTOR)
        messages.append({"role": "assistant", "content": reply["text"]})
        turns.append({"role": "student", "text": student_text})
        turns.append({"role": "tutor", "text": reply["text"],
                      "stop_reason": reply["stop_reason"]})
        tokens_in += reply["input_tokens"]
        tokens_out += reply["output_tokens"]
        model_used = reply["model"]
    cut_off = any(turn.get("stop_reason") == "max_tokens" for turn in turns)
    return {"turns": turns, "model": model_used, "cut_off": cut_off,
            "input_tokens": tokens_in, "output_tokens": tokens_out}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the tutor on every case.")
    parser.add_argument("--prompt", required=True, help="tutor prompt file, e.g. prompts\\tutor_v1.md")
    parser.add_argument("--version", help="label for this run (default: from the file name, e.g. v1)")
    parser.add_argument("--limit", type=int, help="only run the first N cases")
    parser.add_argument("--only", nargs="+", help="only these case IDs")
    parser.add_argument("--overwrite", action="store_true", help="redo cases already saved")
    parser.add_argument("--dry-run", action="store_true",
                        help="use a free stand-in instead of Claude (no key, no cost)")
    args = parser.parse_args()

    common.check_setup(args.dry_run)
    client = common.get_client(args.dry_run)

    prompt_path = Path(args.prompt)
    system_prompt = common.read_text(prompt_path).strip()
    version = args.version or version_from_prompt(prompt_path)
    if args.dry_run:
        version += "-dryrun"  # keeps stand-in replies out of your real results
    out_dir = config.TRANSCRIPTS_DIR / version

    cases = common.read_jsonl(config.CASES_FILE)
    if args.only:
        cases = [case for case in cases if case["case_id"] in args.only]
    cases = cases[: args.limit]

    saved = skipped = failed = 0
    cut_off_cases = []
    tokens_in = tokens_out = 0
    for number, case in enumerate(cases, start=1):
        out_path = out_dir / f"{case['case_id']}.json"
        label = f"[{number}/{len(cases)}] {case['case_id']}"
        if out_path.exists() and not args.overwrite:
            skipped += 1
            print(f"{label}: already saved, skipped")
            continue
        try:
            result = run_case(client, case, system_prompt)
        except Exception as error:  # noqa: BLE001 - log it and keep going
            failed += 1
            common.log_error(f"run_tutor {version} {case['case_id']}: {error}")
            print(f"{label}: FAILED (details in {config.ERROR_LOG.name})")
            continue

        common.write_json(out_path, {
            "case_id": case["case_id"],
            "item_id": case["item_id"],
            "scenario_id": case["scenario_id"],
            "scenario_name": case["scenario_name"],
            "prompt_version": version,
            "prompt_file": prompt_path.as_posix(),
            "tutor_model": result["model"],
            "created_at": common.now_iso(),
            "cut_off": result["cut_off"],
            "turns": result["turns"],
            "usage": {"input_tokens": result["input_tokens"],
                      "output_tokens": result["output_tokens"]},
        })
        saved += 1
        tokens_in += result["input_tokens"]
        tokens_out += result["output_tokens"]
        if result["cut_off"]:
            cut_off_cases.append(case["case_id"])
            print(f"{label}: saved, but a reply was CUT OFF at the length limit")
        else:
            print(f"{label}: saved")

    cost = common.estimate_cost(config.TUTOR_MODEL, tokens_in, tokens_out)
    print(f"\nSaved {saved}, skipped {skipped}, failed {failed}.")
    if cut_off_cases:
        print(f"{len(cut_off_cases)} cut off at the length limit: {', '.join(cut_off_cases)}")
        print("Raise MAX_TOKENS_TUTOR in src/config.py, then rerun those cases with "
              "--only <case IDs> --overwrite.")
    if cost is not None and not args.dry_run:
        print(f"Estimated cost of this run: ${cost:.2f}")
    print(f"Transcripts: {out_dir}")


if __name__ == "__main__":
    main()

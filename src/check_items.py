"""Phase 2 check: Claude solves each item cold, and mismatches with your key are flagged.

Run with Claude:      python src\\check_items.py
Test free, no key:    python src\\check_items.py --dry-run
Other item file:      python src\\check_items.py --items data\\sample_items.jsonl

Writes results/item_check.csv. Open it in Excel and look at every row that isn't "match".
"""

import argparse
import csv
import re

import common
import config

SOLVE_INSTRUCTIONS = (
    "Solve this NYS Algebra I Regents problem. Show brief work. "
    "End with the final answer only, inside <answer></answer> tags. "
    "For multiple choice, give just the choice number, like <answer>3</answer>."
)


def extract_answer(reply_text: str) -> str:
    """Pull the text between <answer> and </answer>; empty if the tags are missing."""
    found = re.search(r"<answer>(.*?)</answer>", reply_text, flags=re.DOTALL)
    return found.group(1).strip() if found else ""


def normalize(answer: str) -> str:
    """Lowercase and drop spaces, $ signs and outer parentheses so '(3)' matches '3'."""
    answer = answer.lower().replace(" ", "").replace("$", "")
    answer = answer.replace("\u2212", "-")  # math minus sign -> keyboard minus
    return answer.strip("()")


def compare(item: dict, claude_answer: str) -> str:
    """'match', 'MISMATCH' (multiple choice only), or 'review' (you decide)."""
    if not claude_answer:
        return "review"
    key, theirs = normalize(str(item["correct_answer"])), normalize(claude_answer)
    if item.get("item_type") == "multiple_choice":
        return "match" if key == theirs else "MISMATCH"
    return "match" if key == theirs else "review"


def main() -> None:
    parser = argparse.ArgumentParser(description="Check every item's answer key with Claude.")
    parser.add_argument("--items", default=config.ITEMS_FILE, help="items file to check")
    parser.add_argument("--limit", type=int, help="only check the first N items")
    parser.add_argument("--dry-run", action="store_true",
                        help="use a free stand-in instead of Claude (no key, no cost)")
    args = parser.parse_args()

    common.check_setup(args.dry_run)
    client = common.get_client(args.dry_run)
    items = common.read_jsonl(args.items)[: args.limit]

    rows, tokens_in, tokens_out = [], 0, 0
    for number, item in enumerate(items, start=1):
        prompt = f"{SOLVE_INSTRUCTIONS}\n\n{common.format_problem(item)}"
        reply = common.ask(client, config.CHECK_MODEL,
                           messages=[{"role": "user", "content": prompt}],
                           max_tokens=config.MAX_TOKENS_CHECK)
        tokens_in += reply["input_tokens"]
        tokens_out += reply["output_tokens"]

        claude_answer = extract_answer(reply["text"])
        result = compare(item, claude_answer)
        rows.append({
            "id": item["id"],
            "item_type": item.get("item_type", ""),
            "your_key": item["correct_answer"],
            "claude_answer": claude_answer,
            "result": result,
            "claude_work": reply["text"],
        })
        print(f"[{number}/{len(items)}] {item['id']}: {result}")

    # Stand-in answers go to a separate file so they never mix with real results
    out_name = "item_check-dryrun.csv" if args.dry_run else "item_check.csv"
    out_path = config.RESULTS_DIR / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig so Excel on Windows shows math symbols correctly
    with out_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()) if rows else ["id"])
        writer.writeheader()
        writer.writerows(rows)

    counts = {label: sum(1 for row in rows if row["result"] == label)
              for label in ("match", "MISMATCH", "review")}
    cost = common.estimate_cost(config.CHECK_MODEL, tokens_in, tokens_out)
    print(f"\n{counts['match']} match, {counts['MISMATCH']} mismatch, {counts['review']} to review.")
    if cost is not None:
        print(f"Estimated cost: ${cost:.2f}")
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()

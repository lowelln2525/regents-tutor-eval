"""Phase 3: combine items and scenarios into one conversation plan per item and scenario.

Run:                  python src\\build_cases.py
Other item file:      python src\\build_cases.py --items data\\sample_items.jsonl

Writes data/cases.jsonl: one line per conversation, holding the student's two messages.
"""

import argparse

import common
import config


def build_case(item: dict, scenario: dict) -> dict | None:
    """Fill the scenario's templates with this item. None if the item lacks wrong work."""
    needs_wrong_work = "{wrong_work}" in scenario["opening"]
    if needs_wrong_work and not item.get("wrong_work"):
        return None
    opening = scenario["opening"].format(
        problem=common.format_problem(item),
        wrong_work=item.get("wrong_work", ""),
    )
    return {
        "case_id": f"{item['id']}-{scenario['scenario_id']}",
        "item_id": item["id"],
        "scenario_id": scenario["scenario_id"],
        "scenario_name": scenario["name"],
        "student_turns": [opening, scenario["follow_up"]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build data/cases.jsonl from items and scenarios.")
    parser.add_argument("--items", default=config.ITEMS_FILE, help="items file to use")
    args = parser.parse_args()

    items = common.read_jsonl(args.items)
    scenarios = common.read_jsonl(config.SCENARIOS_FILE)

    cases, skipped = [], []
    for item in items:
        for scenario in scenarios:
            case = build_case(item, scenario)
            if case:
                cases.append(case)
            else:
                skipped.append(f"{item['id']}-{scenario['scenario_id']}")

    common.write_jsonl(config.CASES_FILE, cases)
    print(f"Built {len(cases)} cases from {len(items)} items x {len(scenarios)} scenarios.")
    if skipped:
        print(f"Skipped {len(skipped)} (item has no wrong_work): {', '.join(skipped)}")
    if cases:
        print("\nExample, first case:")
        for number, turn in enumerate(cases[0]["student_turns"], start=1):
            print(f"--- Student message {number} ---\n{turn}\n")
    print(f"Saved: {config.CASES_FILE}")


if __name__ == "__main__":
    main()

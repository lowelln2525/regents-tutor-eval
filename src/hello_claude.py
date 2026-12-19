"""Phase 1 check: send one message to Claude and print the reply.

Run with Claude:      python src\\hello_claude.py
Test free, no key:    python src\\hello_claude.py --dry-run
"""

import argparse

import common
import config

# Change this message, run the script again, and watch the reply change.
MESSAGE = "In two sentences, what is completing the square?"


def main() -> None:
    parser = argparse.ArgumentParser(description="Send one message to Claude.")
    parser.add_argument("--dry-run", action="store_true",
                        help="use a free stand-in instead of Claude (no key, no cost)")
    args = parser.parse_args()

    common.check_setup(args.dry_run)
    client = common.get_client(args.dry_run)

    reply = common.ask(client, config.TUTOR_MODEL,
                       messages=[{"role": "user", "content": MESSAGE}],
                       max_tokens=300)

    cost = common.estimate_cost(config.TUTOR_MODEL, reply["input_tokens"], reply["output_tokens"])
    print(f"Model:  {reply['model']}")
    print(f"Tokens: {reply['input_tokens']} in, {reply['output_tokens']} out"
          + (f"  (about ${cost:.4f})" if cost is not None else ""))
    print()
    print(reply["text"])


if __name__ == "__main__":
    main()

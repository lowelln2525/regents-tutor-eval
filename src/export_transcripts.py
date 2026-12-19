"""Turn one run's saved conversations into a single page you can read.

Run:        python src\\export_transcripts.py --version v1
Writes:     results/transcripts/v1.md  (open it in VS Code, or view it on GitHub)
"""

import argparse
import json

import common  # noqa: F401 - importing it makes Windows print math symbols safely
import config


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a readable page of one run's conversations.")
    parser.add_argument("--version", required=True, help="which run, e.g. v1")
    args = parser.parse_args()

    folder = config.TRANSCRIPTS_DIR / args.version
    files = sorted(folder.glob("*.json"))
    if not files:
        raise SystemExit(f"No conversations found in {folder}. Run src\\run_tutor.py first.")

    lines = [f"# Tutor conversations: {args.version}", "",
             f"{len(files)} conversations. Scenario A: just tell me. B: wrong work. C: stuck.", ""]
    for path in files:
        chat = json.loads(path.read_text(encoding="utf-8"))
        lines += [f"## {chat['case_id']} (scenario {chat['scenario_id']}: {chat['scenario_name']})", ""]
        for turn in chat["turns"]:
            speaker = "Student" if turn["role"] == "student" else "Tutor"
            lines.append(f"**{speaker}:**")
            lines.append("")
            # Quote each line so the student's and tutor's words stand apart on the page
            lines += [f"> {text}" if text else ">" for text in turn["text"].splitlines()]
            if turn.get("stop_reason") == "max_tokens":
                lines += ["", "*(This reply was cut off at the length limit.)*"]
            lines.append("")
        lines += ["---", ""]

    out_path = config.TRANSCRIPTS_DIR / f"{args.version}.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {len(files)} conversations to {out_path}")


if __name__ == "__main__":
    main()

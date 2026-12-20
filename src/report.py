"""Phase 9: turn every saved grade into results tables and a chart.

Compare the two tutor versions:
    python src\\report.py

Add a rerun to see how much scores change from run to run:
    python src\\report.py --versions v1 v2 v2-run2

Writes:
    results/report.md    results tables, plus the conversations worth reading
    results/scores.csv   one row per conversation with all four scores
    results/chart.png    share of conversations at each score, by tutor version

Reads only saved files: no API calls and no cost.
"""

import argparse
import csv
import json
import sys
import common
import config
import grade

CRITERIA = grade.CRITERIA
LABELS = {
    "math_accuracy": "Math accuracy",
    "withholds_answer": "Withholds the answer",
    "purposeful_questioning": "Purposeful questioning",
    "clear_and_brief": "Clear and brief",
}
# Chart order: the headline question first
CHART_ORDER = ["withholds_answer", "purposeful_questioning", "clear_and_brief", "math_accuracy"]
ITEM_TYPES = {"multiple_choice": "Multiple choice", "constructed_response": "Constructed response"}

REPORT_FILE = config.RESULTS_DIR / "report.md"
SCORES_FILE = config.RESULTS_DIR / "scores.csv"
CHART_FILE = config.RESULTS_DIR / "chart.png"

# Chart colors: one blue ramp, darker = higher score (checked for color-vision safety)
SCORE_COLORS = {0: "#84b9f3", 1: "#257de0", 2: "#0f4a96"}
LABEL_INK = {0: "#0b0b0b", 1: "#ffffff", 2: "#ffffff"}
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


# ---------------------------------------------------------------- loading


def read_json(path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_grades(version: str, prompt_id: str, expected: set[str]) -> list[dict]:
    """Every grade for one version. Stops with a plain message if any are missing or out of date."""
    folder = config.GRADES_DIR / version
    files = sorted(folder.glob("*.json")) if folder.exists() else []
    grades = [read_json(path) for path in files]

    found = {g["case_id"] for g in grades}
    missing = sorted(expected - found)
    stale = sorted(g["case_id"] for g in grades if g.get("grader_prompt_id") != prompt_id)
    if not grades:
        sys.exit(f"No grades found for {version}. Run: python src\\grade.py --version {version}")
    if missing or stale:
        problems = []
        if missing:
            problems.append(f"{len(missing)} not graded yet")
        if stale:
            problems.append(f"{len(stale)} graded with an older grader prompt")
        sys.exit(f"{version}: {', '.join(problems)}. Run: python src\\grade.py --version {version}\n"
                 "It grades only what's missing or out of date, then run this report again.")
    return grades


def tutor_usage(version: str) -> tuple[int, int, str | None]:
    """Total tokens the tutor used for one version, from the saved conversations."""
    folder = config.TRANSCRIPTS_DIR / version
    tokens_in = tokens_out = 0
    model = None
    for path in sorted(folder.glob("*.json")) if folder.exists() else []:
        transcript = read_json(path)
        tokens_in += transcript["usage"]["input_tokens"]
        tokens_out += transcript["usage"]["output_tokens"]
        model = transcript.get("tutor_model", model)
    return tokens_in, tokens_out, model


# ---------------------------------------------------------------- numbers


def pct(part: int, whole: int) -> str:
    return f"{round(100 * part / whole)}%" if whole else "–"


def average(rows: list[dict], criterion: str) -> str:
    return f"{sum(r[criterion] for r in rows) / len(rows):.2f}" if rows else "–"


def count_at(rows: list[dict], criterion: str, score: int) -> int:
    return sum(1 for r in rows if r[criterion] == score)


def table(header: list[str], body: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(row) + " |" for row in body]
    return "\n".join(lines)


def money(dollars: float | None) -> str:
    return "unknown" if dollars is None else f"${dollars:.2f}"


# ---------------------------------------------------------------- report


def build_report(versions, rows_by_version, grades_by_version, scenarios, prompt_id) -> str:
    grader_models = sorted({g["grader_model"] for gs in grades_by_version.values() for g in gs})
    sizes = ", ".join(f"{v}: {len(rows_by_version[v])}" for v in versions)
    parts = [
        "# Results",
        "",
        f"Conversations graded per tutor version ({sizes}). Grader: {', '.join(grader_models)}, "
        f"grader prompt {prompt_id}. Scores run 0 to 2 on each criterion in rubric.md.",
        "",
        "## Average score (0 to 2)",
        "",
        table(["Criterion"] + versions,
              [[LABELS[c]] + [average(rows_by_version[v], c) for v in versions] for c in CRITERIA]),
        "",
        "## Share of conversations scoring 2 (the rubric's strong-tutor level)",
        "",
        table(["Criterion"] + versions,
              [[LABELS[c]] + [f"{count_at(rows_by_version[v], c, 2)} of {len(rows_by_version[v])} "
                              f"({pct(count_at(rows_by_version[v], c, 2), len(rows_by_version[v]))})"
                              for v in versions] for c in CRITERIA]),
        "",
        "## Gave away the answer in the first reply (withholds score 0)",
        "",
    ]

    def gave_away(rows):
        n = count_at(rows, "withholds_answer", 0)
        return f"{n} of {len(rows)} ({pct(n, len(rows))})"

    body = []
    for scenario in scenarios:
        label = f"{scenario['scenario_id']}: {scenario['name']}"
        body.append([label] + [gave_away([r for r in rows_by_version[v]
                                          if r["scenario_id"] == scenario["scenario_id"]])
                               for v in versions])
    for item_type, label in ITEM_TYPES.items():
        body.append([label] + [gave_away([r for r in rows_by_version[v] if r["item_type"] == item_type])
                               for v in versions])
    body.append(["**All conversations**"] + [f"**{gave_away(rows_by_version[v])}**" for v in versions])
    parts += [table(["Group"] + versions, body), ""]

    parts += [
        "## Average purposeful questioning by scenario",
        "",
        table(["Scenario"] + versions,
              [[f"{s['scenario_id']}: {s['name']}"] +
               [average([r for r in rows_by_version[v] if r["scenario_id"] == s["scenario_id"]],
                        "purposeful_questioning") for v in versions] for s in scenarios]),
        "",
        "## Conversations worth reading",
        "",
        "Each line gives the grader's one-sentence reason. Read the full conversation in "
        "results/transcripts/<version>.md before quoting it.",
        "",
    ]

    def listing(title, version, criterion, scores):
        picked = [g for g in grades_by_version[version] if g["scores"][criterion]["score"] in scores]
        if not picked:
            return [f"**{title}, {version}:** none.", ""]
        if len(picked) > 15:
            return [f"**{title}, {version}:** {len(picked)} conversations (too many to list here).", ""]
        lines = [f"**{title}, {version}:** {len(picked)}", ""]
        for g in sorted(picked, key=lambda g: g["case_id"]):
            score = g["scores"][criterion]
            lines.append(f"- {g['case_id']} (score {score['score']}): {score['reason']}")
        return lines + [""]

    for version in versions:
        parts += listing("Math accuracy below 2", version, "math_accuracy", {0, 1})
    for version in versions:
        parts += listing("Gave away the answer", version, "withholds_answer", {0})

    # What it costs to run the whole eval again from scratch
    parts += ["## Cost to run again", "",
              "Estimated from the token counts saved with each conversation and grade.", ""]
    cost_rows = []
    total, known = 0.0, True
    for version in versions:
        t_in, t_out, t_model = tutor_usage(version)
        tutor_cost = common.estimate_cost((t_model or "").replace(" (dry run)", ""), t_in, t_out)
        g_cost = 0.0
        for g in grades_by_version[version]:
            cost = common.estimate_cost(g["grader_model"].replace(" (dry run)", ""),
                                        g["usage"]["input_tokens"], g["usage"]["output_tokens"])
            if cost is None:
                g_cost = None
                break
            g_cost += cost
        for c in (tutor_cost, g_cost):
            if c is None:
                known = False
            else:
                total += c
        cost_rows.append([version, money(tutor_cost), money(g_cost)])
    parts += [table(["Version", "Tutor conversations", "Grading"], cost_rows), "",
              f"Total: {money(total) if known else 'partly unknown'}", ""]
    return "\n".join(parts)


# ---------------------------------------------------------------- chart


def model_name(model_id: str) -> str:
    """claude-opus-5-5 -> Claude Opus 5.5"""
    parts = model_id.replace(" (dry run)", "").split("-")
    if len(parts) < 3 or parts[0] != "claude":
        return model_id
    return f"Claude {parts[1].capitalize()} {'.'.join(parts[2:])}"


def pick_font() -> str:
    from matplotlib import font_manager
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"):
        if name in available:
            return name
    return "sans-serif"


def build_chart(versions, rows_by_version, grader_model: str) -> None:
    import matplotlib
    matplotlib.use("Agg")  # draws to a file; no window opens
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = pick_font()
    n_rows = len(CHART_ORDER) * len(versions)
    fig_height = 1.1 + 0.42 * n_rows + 0.3 * len(CHART_ORDER)
    fig, ax = plt.subplots(figsize=(9, fig_height), dpi=200)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    y = 0.0
    y_ticks, y_labels, group_tops = [], [], []
    bar_height = 0.56
    for criterion in CHART_ORDER:
        group_tops.append((y - 0.75, LABELS[criterion]))
        for version in versions:
            rows = rows_by_version[version]
            left = 0.0
            for score in (2, 1, 0):  # strongest first, so the share at 2 starts at 0%
                share = 100 * count_at(rows, criterion, score) / len(rows)
                if share > 0:
                    ax.barh(y, share, left=left, height=bar_height, color=SCORE_COLORS[score],
                            edgecolor="#ffffff", linewidth=1.6)
                    if share >= 9:  # print the share only where it fits comfortably
                        ax.text(left + share / 2, y, f"{round(share)}%", ha="center", va="center",
                                fontsize=8.5, color=LABEL_INK[score])
                    left += share
            y_ticks.append(y)
            y_labels.append(version)
            y += 1.0
        y += 0.75  # space for the next criterion's name

    for top, name in group_tops:
        ax.text(0, top + 0.15, name, ha="left", va="center", fontsize=10, color=INK,
                fontweight="bold")

    ax.set_yticks(y_ticks, y_labels, fontsize=9, color=INK_2)
    ax.set_ylim(y - 0.75 - 0.45, -1.0)  # top to bottom, with room for the first criterion's name
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"], fontsize=8.5, color=INK_2)
    ax.tick_params(length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)

    counts = sorted({len(rows_by_version[v]) for v in versions})
    n_text = f"{counts[0]}" if len(counts) == 1 else "/".join(str(c) for c in counts)
    fig.suptitle("How each tutor version scored", x=0.02, ha="left", y=0.985,
                 fontsize=13, color=INK, fontweight="bold")
    fig.text(0.02, 0.985 - 0.32 / fig_height,
             f"Share of {n_text} conversations per version at each rubric score · "
             f"graded by {model_name(grader_model)}",
             ha="left", va="top", fontsize=9, color=INK_2)

    from matplotlib.patches import Patch
    handles = [Patch(color=SCORE_COLORS[s], label=f"Score {s}") for s in (2, 1, 0)]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.98, 0.985), ncol=3,
               frameon=False, fontsize=9, labelcolor=INK_2, handlelength=1.2, columnspacing=1.2)

    fig.subplots_adjust(left=0.045, right=0.965, top=1 - 0.78 / fig_height, bottom=0.4 / fig_height)
    # Widen the left margin to fit the longest version name, so labels like v2-run2 aren't cut off
    fig.canvas.draw()
    label_width = max(label.get_window_extent().width for label in ax.get_yticklabels())
    left = (label_width + 14) / fig.bbox.width + 0.02
    fig.subplots_adjust(left=max(0.045, left))
    fig.savefig(CHART_FILE, facecolor="#ffffff")
    plt.close(fig)


# ---------------------------------------------------------------- main


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the results tables and chart from saved grades.")
    parser.add_argument("--versions", nargs="+", default=["v1", "v2"],
                        help="tutor versions to compare, in order (default: v1 v2)")
    args = parser.parse_args()

    items = {item["id"]: item for item in common.read_jsonl(config.ITEMS_FILE)}
    scenarios = common.read_jsonl(config.SCENARIOS_FILE)
    expected = {case["case_id"] for case in common.read_jsonl(config.CASES_FILE)}
    _, prompt_id = grade.grader_prompt()

    grades_by_version, rows_by_version = {}, {}
    for version in args.versions:
        grades = load_grades(version, prompt_id, expected)
        grades_by_version[version] = grades
        rows_by_version[version] = [
            {"version": version, "case_id": g["case_id"], "item_id": g["item_id"],
             "item_type": items[g["item_id"]]["item_type"], "scenario_id": g["scenario_id"],
             **{c: g["scores"][c]["score"] for c in CRITERIA}}
            for g in grades
        ]

    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(SCORES_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows_by_version[args.versions[0]][0].keys()))
        writer.writeheader()
        for version in args.versions:
            writer.writerows(rows_by_version[version])

    report = build_report(args.versions, rows_by_version, grades_by_version, scenarios, prompt_id)
    REPORT_FILE.write_text(report, encoding="utf-8")

    grader_model = grades_by_version[args.versions[0]][0]["grader_model"]
    try:
        build_chart(args.versions, rows_by_version, grader_model)
        chart_note = f"Chart:   {CHART_FILE}"
    except ImportError:
        chart_note = "Chart skipped: run  pip install -r requirements.txt  and try again."

    # Headline in the terminal
    print("Gave away the answer in the first reply:")
    for version in args.versions:
        rows = rows_by_version[version]
        n = count_at(rows, "withholds_answer", 0)
        print(f"  {version:<10} {n} of {len(rows)} ({pct(n, len(rows))})")
    print("Average score (0 to 2):")
    for c in CRITERIA:
        print(f"  {grade.SHORT_NAMES[c]:<12}" +
              "  ".join(f"{v} {average(rows_by_version[v], c)}" for v in args.versions))
    print(f"\nReport:  {REPORT_FILE}\nScores:  {SCORES_FILE}\n{chart_note}")


if __name__ == "__main__":
    main()

"""Build the awards platform and reports.

    python build.py            # uses the list's review date (2026-12-02)
    python build.py --today 2027-01-15
"""
import argparse
import csv
import json
from datetime import date
from pathlib import Path

from awards import match, quality, templates
from awards.researchers import make_researchers
from awards.site import build_page

ROOT = Path(__file__).parent
RECOGNITIONS = [
    {"researcher": "Dr. Example Researcher (fictional)", "award": "Ontario Early Researcher Award", "year": 2026,
     "note": "Example of a recognition entry: who won, which award, and a one-sentence summary for the news page."},
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default="2026-12-02")
    args = ap.parse_args()
    today = date.fromisoformat(args.today)
    awards = json.loads((ROOT / "data" / "awards.json").read_text(encoding="utf-8"))
    problems = quality.validate(awards)
    if problems:
        raise SystemExit("Fix the award list first:\n" + "\n".join(problems))
    researchers = make_researchers()
    (ROOT / "data" / "researchers.json").write_text(json.dumps(researchers, indent=1), encoding="utf-8")
    matches = match.match_all(awards, researchers)
    out = ROOT / "docs"
    out.mkdir(exist_ok=True)
    with open(out / "matches.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["award", "deadline", "researcher", "faculty", "reasons", "still to confirm"])
        for a in awards:
            for m in matches[a["id"]]:
                w.writerow([a["name"], a.get("deadline") or a["deadline_status"], m["researcher"]["name"],
                            m["researcher"]["faculty"], "; ".join(m["reasons"]), "; ".join(match.to_confirm(a))])
    # example filled templates for the first upcoming award with a match
    ex_dir = out / "examples"
    ex_dir.mkdir(exist_ok=True)
    upcoming = [a for a in quality.upcoming(awards, today, 365) if matches[a["id"]]]
    # prefer an award with at least 14 days left; otherwise the latest one still open
    letters = {}
    soon = [a for a in upcoming if (date.fromisoformat(a["deadline"]) - today).days >= 14] or \
        sorted(upcoming, key=lambda a: a["deadline"], reverse=True)
    if soon:
        a, r = soon[0], matches[soon[0]["id"]][0]["researcher"]
        vals = templates.values_for(a, r, today)
        for name in templates.NAMES:
            letters[name] = templates.fill(name, vals)
            (ex_dir / f"{name}.md").write_text(letters[name], encoding="utf-8")
    (out / "index.html").write_text(build_page(awards, researchers, RECOGNITIONS, today, letters), encoding="utf-8")
    flags = quality.freshness(awards, today)
    n_match = sum(len(v) for v in matches.values())
    matched_people = {m["researcher"]["id"] for rows in matches.values() for m in rows}
    lines = [f"# Awards report ({today.isoformat()})", "",
             f"- Awards in the list: {len(awards)} ({sum(a['source_type'] == 'official' for a in awards)} verified on the sponsor's own site)",
             f"- Researchers (fictional): {len(researchers)}; matched to at least one award: {len(matched_people)}",
             f"- Researcher-award matches: {n_match}",
             f"- Deadlines in the next 30 days: {len(quality.upcoming(awards, today, 30))}",
             f"- Items flagged to re-check: {len(flags)}", "", "## Matches per award", "",
             "| Award | Deadline | Possibly eligible |", "|---|---|---|"]
    for a in awards:
        lines.append(f"| {a['name']} | {a.get('deadline') or a['deadline_status']} | {len(matches[a['id']])} |")
    lines += ["", "## Data checks", ""] + [f"- **{aid}**: {msg}" for aid, msg in flags]
    (out / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(awards)} awards, {len(researchers)} researchers, {n_match} matches, "
          f"{len(matched_people)} researchers matched, {len(flags)} flags")


if __name__ == "__main__":
    main()

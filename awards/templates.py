"""Fill communication templates (reference requests, follow-ups, nomination letters, announcements)."""
import re
from datetime import date, timedelta
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
NAMES = ["reference_request", "follow_up", "nomination_letter", "award_announcement"]


def placeholders(name):
    return sorted(set(re.findall(r"\{(\w+)\}", (TEMPLATES / f"{name}.md").read_text(encoding="utf-8"))))


def fill(name, values):
    """Fill a template; refuses to return text with an unfilled {placeholder}."""
    text = (TEMPLATES / f"{name}.md").read_text(encoding="utf-8")
    missing = [p for p in placeholders(name) if p not in values]
    if missing:
        raise KeyError(f"{name}: missing values for {missing}")
    return text.format(**values)


def _d(d):
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def values_for(award, researcher, today, sender=("Awards Platform Team", "Project Assistant")):
    deadline = date.fromisoformat(award["deadline"]) if award.get("deadline") else today + timedelta(days=60)
    first = researcher["name"].replace("Dr. ", "").split()[0]
    # letters are due two weeks before the deadline, but never sooner than a week from today
    letter_due = max(deadline - timedelta(days=14), min(today + timedelta(days=7), deadline - timedelta(days=3)))
    return {
        "award_name": award["name"], "sponsor": award["sponsor"],
        # skip "from <sponsor>" when the award name already says it (e.g. Fellow of the Royal Society of Canada)
        "award_from": "" if award["sponsor"].lower() in award["name"].lower() else f" from {award['sponsor']}",
        "researcher_name": researcher["name"], "researcher_first": first,
        "faculty": f"Faculty of {researcher['faculty']}", "research_focus": researcher["research_focus"],
        "deadline": _d(deadline),
        "letter_due": _d(letter_due),
        "reply_by": _d(min(today + timedelta(days=3), letter_due)),
        "criteria": award["eligibility_text"],
        "referee_name": "[Referee name]", "nominator_name": "[Nominator name]",
        "nominator_title": "[Nominator title]", "sender_name": sender[0], "sender_title": sender[1],
    }

"""Keep the awards list accurate and up to date.

- validate(): every award has the fields the platform needs, a source link and a verification date
- freshness(): flags awards to re-check: verified too long ago, or the deadline has passed and
  the next cycle's date is not known yet
- upcoming(): deadlines in the next N days, for reminders
"""
from datetime import date, timedelta

REQUIRED = ["id", "name", "sponsor", "fields", "career_stage", "eligibility_text", "how_to_apply",
            "source_url", "source_type", "verified_on", "deadline_status"]
STAGES = {"early", "mid", "senior", "any"}
FIELDS = {"NSE", "SSH", "Health", "Arts", "Engineering", "Humanities"}
MAX_AGE_DAYS = 120


def validate(awards):
    problems, ids = [], set()
    for a in awards:
        aid = a.get("id", "?")
        for f in REQUIRED:
            if a.get(f) in (None, "", []):
                problems.append(f"{aid}: missing {f}")
        if aid in ids:
            problems.append(f"{aid}: duplicate id")
        ids.add(aid)
        if not str(a.get("source_url", "")).startswith("https://"):
            problems.append(f"{aid}: source link must be https")
        if a.get("career_stage") not in STAGES:
            problems.append(f"{aid}: unknown career stage {a.get('career_stage')}")
        bad = set(a.get("fields", [])) - FIELDS
        if bad:
            problems.append(f"{aid}: unknown field(s) {sorted(bad)}")
        for key in ("deadline", "verified_on"):
            if a.get(key):
                try:
                    date.fromisoformat(a[key])
                except ValueError:
                    problems.append(f"{aid}: {key} is not YYYY-MM-DD")
    return problems


def freshness(awards, today):
    flags = []
    for a in awards:
        age = (today - date.fromisoformat(a["verified_on"])).days
        if age > MAX_AGE_DAYS:
            flags.append((a["id"], f"last verified {age} days ago: re-check the official page"))
        if a.get("deadline") and date.fromisoformat(a["deadline"]) < today:
            flags.append((a["id"], f"deadline {a['deadline']} has passed: look for the next cycle's date"))
        if a.get("source_type") != "official":
            flags.append((a["id"], "details come from a university research office: confirm on the sponsor's site"))
    return flags


def upcoming(awards, today, days=60):
    end = today + timedelta(days=days)
    rows = [a for a in awards if a.get("deadline") and today <= date.fromisoformat(a["deadline"]) <= end]
    return sorted(rows, key=lambda a: a["deadline"])

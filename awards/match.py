"""Match researchers to award opportunities and explain every decision.

Each rule returns (passed, reason). A researcher is "eligible" only if every rule passes.
Rules that need a human judgment (for example "outstanding career achievement") are never
decided by the code: they are listed as "to confirm" so a person checks them.
"""
from datetime import date

from .researchers import REPORT_YEAR

STAGE_YEARS = {"early": (0, 10), "mid": (8, 20), "senior": (15, 60), "any": (0, 60)}


def career_stage(r):
    y = REPORT_YEAR - r["phd_year"]
    return "early" if y <= 10 else "mid" if y <= 20 else "senior"


def check(award, r):
    rules = award.get("rules", {})
    out = []
    years_phd = REPORT_YEAR - r["phd_year"]

    field_ok = r["field"] in award["fields"]
    out.append((field_ok, f"field {r['field']} {'is' if field_ok else 'is not'} covered"))
    if "disciplines" in award:
        ok = r["discipline"] in award["disciplines"]
        out.append((ok, f"discipline {r['discipline']} {'is' if ok else 'is not'} one of the award's fields"))
    lo, hi = STAGE_YEARS[award["career_stage"]]
    if award["career_stage"] != "any":
        ok = lo <= years_phd <= hi
        art = "an" if award["career_stage"][0] in "aeiou" else "a"
        out.append((ok, f"{years_phd} years since PhD fits {art} {award['career_stage']}-career award"
                    if ok else f"{years_phd} years since PhD is outside {art} {award['career_stage']}-career award"))
    if "max_years_independent" in rules:
        ok = r["years_independent"] <= rules["max_years_independent"]
        out.append((ok, f"{r['years_independent']} years in an independent position "
                        f"({'within' if ok else 'over'} the {rules['max_years_independent']}-year limit)"))
    if "max_years_since_phd" in rules:
        ok = years_phd <= rules["max_years_since_phd"]
        out.append((ok, f"{years_phd} years since PhD ({'within' if ok else 'over'} the "
                        f"{rules['max_years_since_phd']}-year limit)"))
    if "phd_on_or_after" in rules:
        cutoff = date.fromisoformat(rules["phd_on_or_after"]).year
        ok = r["phd_year"] >= cutoff
        out.append((ok, f"PhD in {r['phd_year']} ({'meets' if ok else 'is before'} the {cutoff} cut-off)"))
    if "requires_grant" in rules:
        ok = rules["requires_grant"] in r["grants"]
        out.append((ok, f"{'holds' if ok else 'does not hold'} {rules['requires_grant']} funding"))
    if "citizenship" in rules:
        ok = r["citizenship"] in rules["citizenship"]
        out.append((ok, f"status '{r['citizenship']}' {'meets' if ok else 'does not meet'} the citizenship rule"))
    if rules.get("tenure_track_untenured"):
        ok = r["tenure_status"] == "tenure-track"
        out.append((ok, "tenure-track, not yet tenured" if ok else "already tenured"))
    if "not_previously_held" in rules:
        ok = rules["not_previously_held"] not in r["previous_awards"]
        out.append((ok, "has not held this award before" if ok else "already held this award"))
    if rules.get("team_only"):
        out.append((True, "team award: confirm the co-nominees"))
    return out


def to_confirm(award):
    """What a person still has to check, because code can't judge it."""
    items = ["the research record meets the award's excellence criteria"]
    rules = award.get("rules", {})
    if rules.get("self_nomination") is False:
        items.append("a nominator (self-nomination not allowed)")
    if rules.get("institution_nominates"):
        items.append("the university's internal selection")
    if rules.get("nominator_in_germany"):
        items.append("a nominator working in Germany")
    if rules.get("team_only"):
        items.append("team members from different disciplines")
    return items


def match_all(awards, researchers):
    """Return {award_id: [ {researcher, reasons} ...]} for researchers who pass every rule."""
    result = {}
    for a in awards:
        rows = []
        for r in researchers:
            checks = check(a, r)
            if all(ok for ok, _ in checks):
                rows.append({"researcher": r, "reasons": [why for _, why in checks]})
        result[a["id"]] = rows
    return result


def awards_for(researcher, awards):
    """The reverse view: every award a researcher qualifies for."""
    return [a for a in awards if all(ok for ok, _ in check(a, researcher))]

import json
from datetime import date
from pathlib import Path

import pytest

from awards import match, quality, templates
from awards.researchers import make_researchers
from awards.site import build_page

ROOT = Path(__file__).resolve().parent.parent
AWARDS = json.loads((ROOT / "data" / "awards.json").read_text(encoding="utf-8"))
TODAY = date(2026, 11, 28)


def person(**kw):
    base = {"id": "T1", "name": "Dr. Test Person", "faculty": "Science", "field": "NSE", "discipline": "physics",
            "phd_year": 2018, "years_independent": 6, "tenure_status": "tenure-track", "citizenship": "citizen",
            "grants": ["NSERC"], "previous_awards": [], "research_focus": "physics research"}
    base.update(kw)
    return base


def award(aid):
    return next(a for a in AWARDS if a["id"] == aid)


def eligible(aid, r):
    return all(ok for ok, _ in match.check(award(aid), r))


# ---------- the award list ----------

def test_award_list_is_complete_and_sourced():
    assert quality.validate(AWARDS) == []
    assert len(AWARDS) >= 15
    assert all(a["source_url"].startswith("https://") and a["verified_on"] for a in AWARDS)


def test_validate_catches_bad_entries():
    bad = [{"id": "x", "name": "X", "sponsor": "S", "fields": ["Space"], "career_stage": "teen",
            "eligibility_text": "", "how_to_apply": "a", "source_url": "http://x", "source_type": "official",
            "verified_on": "28/11/2026", "deadline_status": "?"}]
    msgs = " ".join(quality.validate(bad))
    for expected in ["missing eligibility_text", "https", "career stage", "unknown field", "verified_on"]:
        assert expected in msgs


# ---------- matching rules ----------

def test_mcdonald_needs_nserc_grant_and_ten_years():
    assert eligible("nserc-mcdonald", person())
    assert not eligible("nserc-mcdonald", person(grants=[]))
    assert not eligible("nserc-mcdonald", person(years_independent=11))


def test_sloan_needs_listed_discipline_and_untenured():
    assert eligible("sloan", person(discipline="computer science"))
    assert not eligible("sloan", person(discipline="civil engineering"))
    assert not eligible("sloan", person(tenure_status="tenured"))


def test_citizenship_rules():
    ssh = dict(field="SSH", discipline="history", grants=["SSHRC"], phd_year=2000)
    assert eligible("sshrc-impact", person(**ssh))
    assert not eligible("sshrc-impact", person(**ssh, citizenship="work permit"))
    assert not eligible("killam-prizes", person(field="SSH", phd_year=1995, citizenship="permanent resident"))


def test_era_cutoff_and_not_held_before():
    assert eligible("ontario-era", person(phd_year=2016))
    assert not eligible("ontario-era", person(phd_year=2015))
    assert not eligible("ontario-era", person(phd_year=2019, previous_awards=["ontario-era"]))


def test_field_mismatch_and_reasons_are_explained():
    reasons = [why for _, why in match.check(award("gairdner-international"), person())]
    assert any("is not covered" in w for w in reasons)


def test_human_checks_are_listed_not_decided():
    items = match.to_confirm(award("humboldt-award"))
    assert "a nominator working in Germany" in items
    assert any("excellence" in i for i in items)


def test_match_all_counts_are_consistent():
    researchers = make_researchers()
    m = match.match_all(AWARDS, researchers)
    for r in researchers[:10]:
        mine = {a["id"] for a in match.awards_for(r, AWARDS)}
        assert mine == {aid for aid, rows in m.items() if any(x["researcher"]["id"] == r["id"] for x in rows)}


# ---------- keeping it up to date ----------

def test_freshness_flags():
    flags = dict(quality.freshness(AWARDS, TODAY))
    assert "molson-prizes" in flags  # 2024 deadline is stale
    assert "nserc-mcdonald" not in flags  # official, upcoming, just verified
    later = quality.freshness(AWARDS, date(2027, 6, 1))
    assert any("days ago" in msg for _, msg in later)


def test_upcoming_deadlines_sorted():
    up = quality.upcoming(AWARDS, TODAY, 30)
    assert [a["deadline"] for a in up] == sorted(a["deadline"] for a in up)
    assert {a["id"] for a in up} >= {"nserc-mcdonald", "nserc-polanyi"}


# ---------- templates ----------

@pytest.mark.parametrize("name", templates.NAMES)
def test_templates_fill_completely(name):
    r = person()
    vals = templates.values_for(award("nserc-mcdonald"), r, TODAY)
    text = templates.fill(name, vals)
    assert "{" not in text and r["name"] in text


def test_template_refuses_missing_values():
    with pytest.raises(KeyError):
        templates.fill("reference_request", {"award_name": "X"})


def test_letter_dates_make_sense():
    vals = templates.values_for(award("nserc-mcdonald"), person(), TODAY)
    from datetime import datetime
    parse = lambda s: datetime.strptime(s, "%B %d, %Y").date()  # noqa: E731
    assert TODAY < parse(vals["reply_by"]) <= parse(vals["letter_due"]) < parse(vals["deadline"])


# ---------- the page ----------

def test_page_contains_data_and_no_raw_script_breaks():
    html = build_page(AWARDS, make_researchers(), [], TODAY)
    assert html.count("<script") == 2 and "Research Awards Platform" in html
    for a in AWARDS:
        assert a["source_url"] in html


def test_letters_tab_shows_filled_letters():
    page = build_page(AWARDS, make_researchers(), [], TODAY, {"reference_request": "Dear <Referee>, please write"})
    assert "letters-tab" in page and "Request for a reference letter" in page
    assert "Dear &lt;Referee&gt;, please write" in page  # letter text is escaped


def test_page_includes_failed_checks_for_each_researcher():
    page = build_page(AWARDS, make_researchers(), [], TODAY)
    assert "Not eligible, and why" in page and '"checks"' in page

# Research Awards Matcher

![tests](https://github.com/Snehachowdary56/research-awards-matcher/actions/workflows/ci.yml/badge.svg)

A small **awards platform** that helps a research office link faculty researchers with award opportunities:

1. **Award data** for 16 real Canadian and international research awards (NSERC, SSHRC, Killam, Royal Society of Canada, Sloan, Guggenheim, Humboldt, Gairdner and others). Each award records eligibility, career stage, deadline, how to apply and value, with a **source link and the date it was checked**.
2. **Matching:** suggests which researchers may be eligible for each award, and explains why. For example: "6 years in an independent position, within the 10-year limit; holds NSERC funding".
3. **An awards page** that researchers can browse: filter by field and career stage, see deadlines (with "due soon" warnings), and look up awards by researcher. It also has a recognition section and a data checks tab.
4. **Keeping it up to date:** automatic checks flag awards whose deadline has passed without a new date, details that came from a secondary source, and anything not re-verified in 120 days.
5. **Communication templates:** reference request, follow-up reminder, nomination letter outline and award announcement, filled automatically for a researcher and award.

> **Researcher profiles are made up** (40 fictional people). No real personal information is used, in line with privacy guidelines. The award details are real but can change: always confirm on the sponsor's site before applying.

**Live site:** https://snehachowdary56.github.io/research-awards-matcher/ ·
**Matches:** [docs/matches.csv](docs/matches.csv) · **Summary:** [docs/REPORT.md](docs/REPORT.md) ·
**Example letters:** [docs/examples/](docs/examples/)

![Awards page](docs/screenshot.png)

## Results (list reviewed 2026-12-02)

| | |
|---|---|
| Awards in the list | 16 (11 verified on the sponsor's own website, 5 from university research office pages) |
| Researchers (fictional) | 40, every one matched to at least one award |
| Researcher-award matches | 199 |
| Deadlines in the next 30 days | 3 (NSERC McDonald Fellowships Dec 14, Royal Society of Canada Dec 14–15) |
| Items flagged to re-check | 15 (for example, the 4 NSERC prizes closed on Nov 30 and the next cycle's date is not posted yet) |

**Re-check on 2026-12-02:** the Molson Prizes deadline was updated from 2024 to **October 7, 2026**, found on
university research office pages because the Canada Council page still shows 2024 (so its source is now marked
secondary). SSHRC Impact Awards: the 2027 competition is expected to launch in December 2026 with changed categories.
Killam Prizes (May 28, 2026) and Ontario ERA (Round 20 pending launch) confirmed unchanged.
The awards page counts days to each deadline from the viewer's own date, so countdowns stay correct.

## How the data was collected and checked

- **Collecting:** award details were gathered with an **AI research assistant**.
- **Checking:** every field was then checked against the linked page. The `source_type` field says whether that page is the sponsor's own ("official") or a university research office page.
- **Unclear deadlines:** where a deadline was not posted yet, or was only available from a secondary page, the `deadline_status` field says so ("pending launch", "last known", "from a university research office").
- **Unverified values:** award amounts that could not be confirmed on an official page are shown as "See official page" rather than guessed.

## How matching works

[`awards/match.py`](awards/match.py) turns each award's written rules into checks:
- field, and listed disciplines (Sloan);
- career stage (years since PhD);
- years in an independent position (McDonald: 10 or fewer);
- PhD cut-off date (Ontario ERA: on or after 2016-01-01; RSC College: 2011);
- required funding (NSERC or SSHRC);
- citizenship;
- tenure-track but not yet tenured (Sloan);
- not having held the award before (ERA).

A researcher is listed only if **every** check passes, with the reasons shown.

What code can't judge, such as research excellence or finding a nominator, is listed under **"Still to confirm by a person"** instead of being decided automatically.

## Tests

19 tests cover:
- the award list (every entry complete, with an https source and a valid date);
- each matching rule, using edge cases such as 10 versus 11 years and a PhD in 2015 versus 2016;
- the freshness checks and deadline sorting;
- the templates (no unfilled placeholders, and sensible letter dates);
- the generated page.

## Run it

```bash
pip install pytest
python build.py                 # writes docs/ and data/researchers.json
python build.py --today 2027-01-15   # see what changes later in the year
pytest -q
```

## Layout

| Path | What it is |
|---|---|
| `data/awards.json` | the 16 awards with eligibility, deadlines and sources |
| `awards/researchers.py` | fictional researcher profiles |
| `awards/match.py` | eligibility rules and reasons |
| `awards/quality.py` | data validation, freshness flags, upcoming deadlines |
| `awards/templates.py`, `templates/` | communication templates |
| `awards/site.py` | the awards page |

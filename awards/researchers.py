"""Made-up researcher profiles (no real people). Generated from a fixed seed so results are repeatable."""
import random

FACULTIES = {
    "Science": ("NSE", ["chemistry", "physics", "mathematics", "computer science", "biology", "earth system science"]),
    "Engineering": ("NSE", ["civil engineering", "mechanical engineering", "electrical engineering"]),
    "Human Kinetics": ("Health", ["kinesiology", "neuroscience"]),
    "Nursing": ("Health", ["nursing"]),
    "Arts, Humanities and Social Sciences": ("SSH", ["history", "psychology", "economics", "political science",
                                                     "english"]),
    "Business": ("SSH", ["economics", "management"]),
    "Law": ("SSH", ["law"]),
    "Education": ("SSH", ["education"]),
}
FIRST = ["Amara", "Ben", "Chen", "Divya", "Elena", "Farid", "Grace", "Hiro", "Isla", "Jamal", "Kavya", "Liam",
         "Maya", "Noah", "Olu", "Priya", "Quinn", "Rosa", "Sami", "Tara"]
LAST = ["Abbott", "Banerjee", "Clarke", "Dubois", "Evans", "Fraser", "Gill", "Huang", "Ito", "Jensen", "Khan",
        "Lavoie", "Mensah", "Nakamura", "Ortiz", "Patel", "Roy", "Singh", "Tremblay", "Wong"]
REPORT_YEAR = 2026


def make_researchers(n=40, seed=3):
    rng = random.Random(seed)
    people, used = [], set()
    for i in range(n):
        while True:
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
            if name not in used:
                used.add(name)
                break
        faculty = rng.choice(list(FACULTIES))
        field, disciplines = FACULTIES[faculty]
        phd_year = rng.randint(1988, 2022)
        appointed = min(REPORT_YEAR - 1, phd_year + rng.randint(1, 5))
        years_independent = REPORT_YEAR - appointed
        tenured = years_independent >= 6 and rng.random() < 0.9
        grants = []
        if field in ("NSE",) and rng.random() < 0.8:
            grants.append("NSERC")
        if field == "Health" and rng.random() < 0.5:
            grants.append("NSERC" if rng.random() < 0.4 else "CIHR")
        if field == "SSH" and rng.random() < 0.7:
            grants.append("SSHRC")
        people.append({
            "id": f"R{i + 1:03d}",
            "name": f"Dr. {name}",
            "faculty": faculty,
            "field": field,
            "discipline": rng.choice(disciplines),
            "phd_year": phd_year,
            "years_independent": years_independent,
            "tenure_status": "tenured" if tenured else "tenure-track",
            "citizenship": rng.choices(["citizen", "permanent resident", "work permit"], [7, 2, 1])[0],
            "grants": grants,
            "previous_awards": ["ontario-era"] if years_independent >= 8 and rng.random() < 0.3 else [],
            "research_focus": f"{rng.choice(disciplines)} research",
        })
    return people

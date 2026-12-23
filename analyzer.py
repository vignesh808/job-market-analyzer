"""Loading, cleaning, filtering, analysis and charts for job vacancies."""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save charts without needing a display
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
OUT = BASE / "output"
DATA = BASE / "data" / "jobs.csv"

SKILL_ALIASES = {
    "js": "JavaScript", "javascript": "JavaScript", "java": "Java",
    "springboot": "Spring Boot", "react": "React", "reactjs": "React",
    "powerbi": "Power BI", "restapi": "REST API", "restapis": "REST API",
    "sql": "SQL", "git": "Git", "html": "HTML", "css": "CSS",
    "python": "Python", "django": "Django", "pandas": "Pandas",
    "excel": "Excel", "hibernate": "Hibernate",
}
CITY_ALIASES = {"bangalore": "Bengaluru", "cochin": "Kochi"}
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")


def clean_skills(text):
    """Split on , ; | and map spelling variants to one name."""
    found = []
    for raw in re.split(r"[,;|]", str(text)):
        key = re.sub(r"[\s.\-]", "", raw).lower()
        if key:
            name = SKILL_ALIASES.get(key, raw.strip())
            if name not in found:
                found.append(name)
    return found


def clean_location(text):
    city = str(text).strip()
    return CITY_ALIASES.get(city.lower(), city.title())


def parse_experience(text):
    """Return (min_years, max_years). An open range such as '3+' has no max."""
    text = str(text).strip().lower()
    if text == "fresher":
        return 0, 0
    m = re.fullmatch(r"(\d+)\s*(?:(\+)|(?:-|to)\s*(\d+))?\s*(?:years?|yrs?)", text)
    if not m:
        return None, None
    low = int(m[1])
    high = None if m[2] else int(m[3] or low)
    return low, high


def parse_salary(text):
    """Return (min, max) in lakhs per annum, or (None, None) if not readable."""
    t = str(text).lower().replace(",", "")
    num = r"(\d+(?:\.\d+)?)"
    sep = r"\s*(?:-|to)\s*"
    patterns = [
        (rf"{num}{sep}{num}\s*lpa", 1),
        (rf"₹\s*{num}\s*l{sep}₹\s*{num}\s*l", 1),
        (rf"(?:rs\.?|₹)\s*{num}{sep}{num}\s*pa", 1 / 100_000),
        (rf"{num}\s*k{sep}{num}\s*k\s*per month", 12 / 100),   # k/month -> LPA
    ]
    for pattern, factor in patterns:
        m = re.fullmatch(pattern, t.strip())
        if m:
            return round(float(m[1]) * factor, 2), round(float(m[2]) * factor, 2)
    return None, None


def load_jobs(path):
    df = pd.read_csv(path)
    df["location"] = df["location"].map(clean_location)
    df["skill_list"] = df["skills"].map(clean_skills)
    df[["min_exp", "max_exp"]] = pd.DataFrame(
        df["experience"].map(parse_experience).tolist(), index=df.index, dtype="float")
    df[["min_lpa", "max_lpa"]] = pd.DataFrame(
        df["salary"].map(parse_salary).tolist(), index=df.index, dtype="float")
    df["valid_email"] = df["contact_email"].map(
        lambda e: bool(EMAIL_RE.fullmatch(str(e).strip())))
    return df


def filter_jobs(df, skill=None, location=None, max_exp=None):
    mask = pd.Series(True, index=df.index)
    if skill:
        wanted = clean_skills(skill)[0].lower()
        mask &= df["skill_list"].map(lambda s: wanted in [x.lower() for x in s])
    if location:
        mask &= df["location"].str.lower() == clean_location(location).lower()
    if max_exp is not None:
        mask &= df["min_exp"] <= max_exp   # jobs you are eligible to apply for
    return df[mask]


def bar_chart(counts, title, filename, horizontal=False):
    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    if horizontal:
        bars = ax.barh(counts.index[::-1], counts.values[::-1], color="#2a78d6", height=0.65)
        ax.xaxis.set_visible(False)
    else:
        bars = ax.bar(counts.index, counts.values, color="#2a78d6", width=0.6)
        ax.yaxis.set_visible(False)
    ax.bar_label(bars, padding=3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines["bottom" if horizontal else "left"].set_visible(False)
    ax.set_title(title, loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=150)
    plt.close(fig)


def report(df):
    skills = df["skill_list"].explode().value_counts()
    cities = df["location"].value_counts()
    bands = pd.cut(df["min_exp"], [-1, 0, 2, 4, 99],
                   labels=["Fresher / 0", "1-2 yrs", "3-4 yrs", "5+ yrs"]
                   ).value_counts(sort=False)
    paid = df.dropna(subset=["min_lpa"])
    mid = (paid["min_lpa"] + paid["max_lpa"]) / 2
    salary = pd.cut(mid, [0, 5, 7, 9, float("inf")], right=False,
                    labels=["Under 5", "5 to <7", "7 to <9", "9+"]
                    ).value_counts(sort=False)

    print(f"\nVacancies analysed: {len(df)}")
    print("\nTop skills:\n" + skills.head(10).to_string())
    print("\nLocations:\n" + cities.to_string())
    print("\nMinimum experience required:\n" + bands.to_string())
    if len(paid):
        print(f"\nSalary (LPA): lowest {paid['min_lpa'].min()}, highest "
              f"{paid['max_lpa'].max()}, median midpoint {mid.median():.2f} "
              f"({len(paid)} of {len(df)} jobs disclose pay)")
    print(f"Invalid contact emails: {(~df['valid_email']).sum()}")

    OUT.mkdir(exist_ok=True)
    bar_chart(skills.head(10), "Most requested skills (number of jobs)", "skills.png", True)
    bar_chart(cities, "Vacancies by location", "locations.png", True)
    bar_chart(bands, "Vacancies by minimum experience", "experience.png")
    bar_chart(salary, "Vacancies by salary midpoint (LPA)", "salary.png")
    df.drop(columns="skill_list").to_csv(OUT / "cleaned_jobs.csv", index=False)

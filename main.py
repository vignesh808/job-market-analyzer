"""Job Vacancy and Skills Demand Analyzer - menu program."""
from analyzer import DATA, OUT, clean_skills, filter_jobs, load_jobs, report
from matcher import match_jobs, skills_to_learn

COLUMNS = ["job_id", "title", "location", "experience", "salary"]


def ask_years():
    """Return the years typed, or None if left blank."""
    while True:
        text = input("Your experience in years (blank to skip): ").strip()
        if not text:
            return None
        if text.isdecimal():
            return int(text)
        print("Please enter a whole number.")


def search(df):
    skill = input("Skill (blank for any): ").strip(" ,;|")
    location = input("Location (blank for any): ").strip()
    found = filter_jobs(df, skill or None, location or None, ask_years())
    print(found[COLUMNS].to_string(index=False) if len(found) else "No matching jobs.")


def skill_gap(df):
    mine = clean_skills(input("Your skills, separated by commas: ").lower())
    # match typed names to dataset names regardless of capital letters
    known = {s.lower(): s for skills in df["skill_list"] for s in skills}
    mine = [known.get(s.lower(), s) for s in mine]
    if not mine:
        print("Enter at least one skill.")
        return
    matches = match_jobs(df, mine)
    print("\nBest 5 matches:")
    for row in matches.head(5).itertuples():
        missing = ", ".join(row.missing) or "nothing"
        print(f"{row.match_pct:3}%  {row.job_id}  {row.title} ({row.location}) - missing: {missing}")
    for name, count in skills_to_learn(matches):
        print(f"Learning {name} would complete {count} more job(s).")


def main():
    df = load_jobs(DATA)
    while True:
        print("\n1. Full report and charts\n2. Search jobs\n3. Skill gap matcher\n4. Exit")
        choice = input("Choose 1-4: ").strip()
        if choice == "1":
            report(df)
            print(f"\nCharts saved in {OUT}")
        elif choice == "2":
            search(df)
        elif choice == "3":
            skill_gap(df)
        elif choice == "4":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()

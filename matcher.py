"""Skill gap matcher: compare your skills with each vacancy using sets."""
from collections import Counter


def match_jobs(df, my_skills):
    """Return jobs ranked by the percentage of required skills you have."""
    mine = set(my_skills)
    result = df.copy()
    result["missing"] = result["skill_list"].map(
        lambda need: [s for s in need if s not in mine])
    result["match_pct"] = [
        round(100 * (len(need) - len(miss)) / len(need)) if need else 0
        for need, miss in zip(result["skill_list"], result["missing"])]
    return result.sort_values(["match_pct", "job_id"], ascending=[False, True])


def skills_to_learn(matches, top=3):
    """Skills that are the only thing missing from the most jobs."""
    one_away = Counter(m[0] for m in matches["missing"] if len(m) == 1)
    return one_away.most_common(top)

from discovery import R, cache
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
import pandas as pd
import os


def collect():
    agent = f"EgyptCalendarUniversity/1.0 ({os.environ['CONTACT_EMAIL']})"
    robots = cache(
        "ifta_robots.txt", "https://www.dar-alifta.org/robots.txt", lambda b: 0, agent
    )
    policy = RobotFileParser()
    policy.parse(robots.read_text(encoding="utf-8-sig").splitlines())
    for r in pd.read_csv("ifta.csv").itertuples():
        if not policy.can_fetch(agent, r.url):
            raise PermissionError(r.url)
        cache(f"ifta{r.article}.html", r.url, lambda b: 1, agent)


from pathlib import Path
import re
from urllib.parse import quote


def read_start(article, year, rule):
    """Parse the first-day sentence, excluding the preceding sighting date."""
    path = next(R.glob(f"*_ifta{article}.html"))
    soup = BeautifulSoup(path.read_text(encoding="utf8"), "lxml")
    text = re.sub("[ً-ْـ]", "", " ".join(soup.stripped_strings))
    text = " ".join(text.split())
    match = re.search(
        r"الموافق ([^،.]{1,35}?) من شهر (\S+) لعام ألفين و(\S+) وعشرين ميلاديا هو أول أيام شهر (.*?) لعام",
        text,
    )
    if not match:
        raise ValueError(path)
    day, month, y, hijri = match.groups()
    days = {
        "الرابع": 4,
        "السابع": 7,
        "العاشر": 10,
        "السادس عشر": 16,
        "التاسع عشر": 19,
        "الواحد والعشرين": 21,
        "الرابع والعشرين": 24,
        "السادس والعشرين": 26,
        "الثامن والعشرين": 28,
        "الواحد والثلاثين": 31,
    }
    months = {
        "مارس": 3,
        "إبريل": 4,
        "مايو": 5,
        "يونيو": 6,
        "يونيه": 6,
        "يوليو": 7,
        "أغسطس": 8,
        "سبتمبر": 9,
    }
    if {"ثلاثة": 2023, "أربعة": 2024, "خمسة": 2025}[y] != year or hijri != {
        "movable2": "المحرم",
        "movable3": "ربيع الأول",
        "movable4": "شوال",
        "movable5": "ذي الحجة",
    }[rule]:
        raise ValueError(f"Wrong announcement in {path}")
    return pd.Timestamp(year, months[month], days[day]), match.group(), path.name


def audit(h):
    sources = pd.read_csv(Path(__file__).resolve().parents[1] / "ifta.csv")
    evidence = []
    for r in sources.itertuples():
        if r.year not in h.year.values:
            continue
        start, excerpt, file = read_start(r.article, r.year, r.rule)
        evidence.append(
            [r.year, r.rule, start, quote(r.url, safe=":/-"), file, excerpt]
        )
    refs = pd.DataFrame(
        evidence,
        columns=[
            "year",
            "rule",
            "Month_Start",
            "Official_Source",
            "Snapshot",
            "Evidence",
        ],
    )
    refs.to_csv("reports/official_evidence.csv", index=False, encoding="utf-8-sig")
    result = h.merge(
        refs.drop(columns="Evidence"),
        how="left",
        on=["year", "rule"],
        validate="many_to_one",
    )
    result["Calculated_Date"] = result.date
    # Hijri days start at one. Keep each Eid day aligned with its own rule.
    result["Official_Date"] = result.Month_Start + pd.to_timedelta(
        result.Hijri_Day.fillna(1) - 1, unit="D"
    )
    result["Difference_Days"] = (
        result.Calculated_Date - result.Official_Date
    ).dt.days.astype("Int64")
    result["Match_Status"] = result.Difference_Days.map(
        {0: "Match"}, na_action="ignore"
    ).fillna("Mismatch")
    result.loc[result.Official_Date.isna(), "Match_Status"] = "Outside Hijri scope"
    result.loc[result.date.isna(), "Match_Status"] = "Missing API date"
    result.to_csv("reports/holiday_matching.csv", index=False)
    result[result.Match_Status == "Mismatch"].to_csv(
        "reports/holiday_discrepancies.csv", index=False
    )
    return result

from official import audit
from discovery import C, cache, R
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
from dateutil.easter import easter, EASTER_ORTHODOX
from datetime import timedelta, datetime
import pandas as pd, holidays, os, re


def parse(b):
    soup = BeautifulSoup(b, "lxml", from_encoding="utf-8")
    for sup in soup.select("sup"):
        sup.decompose()
    rows = []
    for kind, t in zip(
        ["fixed", "movable"], soup.select("table.wikitable")[:2], strict=True
    ):
        for i, tr in enumerate(t.select("tr")[1:], 1):
            cells = [c.get_text(" ", strip=True) for c in tr.select("td")]
            rows.append([kind + str(i), kind, *cells[:3]])
    return pd.DataFrame(rows, columns=["rule", "kind", "pattern", "holiday", "arabic"])


def scrape():
    if list(R.glob("*_holidays.html")):
        return
    email = os.environ["CONTACT_EMAIL"]
    assert re.fullmatch(r"[^@ ]+@[^@ ]+\.[^@ ]+", email)
    agent = f"EgyptCalendarUniversity/1.0 ({email})"
    robots = cache(
        "robots.txt", "https://en.wikipedia.org/robots.txt", lambda b: 0, agent
    )
    policy = RobotFileParser()
    policy.parse(robots.read_text(encoding="utf-8").splitlines())
    if not policy.can_fetch(agent, C["wiki"]):
        raise PermissionError("Disallowed by robots.txt")
    cache("holidays.html", C["wiki"], lambda b: len(parse(b)), agent)


def expand(days):
    """Expand nominal dates and audit start differences against a secondary reference."""
    rules = parse(next(R.glob("*_holidays.html")).read_bytes())
    rules.to_csv("data/interim/rules.csv", index=False)
    months = {
        "Muharram": (1, "Islamic New Year"),
        "Rabi' al-Awwal": (3, "Prophet's Birthday"),
        "Shawwal": (10, "Eid al-Fitr"),
        "Zul-Higga": (12, "Eid al-Adha"),
    }
    out = []
    for y in C["years"]:
        ref = holidays.EG(years=y, language="en_US", observed=False)
        yr = days[days.date.dt.year == y].drop_duplicates("date")
        for r in rules.itertuples():
            reference = None
            if r.kind == "fixed":
                dates = [datetime.strptime(f"{y} {r.pattern}", "%Y %B %d").date()]
            elif "Sham" in r.holiday:
                dates = [easter(y, EASTER_ORTHODOX) + timedelta(days=1)]
            else:
                first, last, name = re.fullmatch(
                    r"(\d+)(?:[–-](\d+))? (.+)", r.pattern
                ).groups()
                month, label = months[name]
                dates = sorted(
                    yr.loc[
                        (yr.hijri_month == month)
                        & yr.hijri_day.between(int(first), int(last or first)),
                        "date",
                    ].dt.date
                )
                reference = min((d for d, n in ref.items() if label in n), default=None)
            for d in dates or [None]:
                out.append(
                    [
                        r.rule,
                        r.kind,
                        r.holiday,
                        y,
                        d,
                        reference,
                        (min(dates) - reference).days if dates and reference else None,
                    ]
                )
    h = pd.DataFrame(
        out,
        columns=[
            "rule",
            "kind",
            "holiday",
            "year",
            "date",
            "reference_start",
            "start_delta_days",
        ],
    )
    h.date = pd.to_datetime(h.date)
    h["matched"] = h.date.isin(days.date)
    h["Hijri_Day"] = (
        h.date.map(days.drop_duplicates("date").set_index("date").hijri_day)
        .where(h.rule.isin(["movable2", "movable3", "movable4", "movable5"]))
        .astype("Int64")
    )
    return audit(h)

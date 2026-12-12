from discovery import *
import re, logging
from difflib import SequenceMatcher
from zoneinfo import ZoneInfo

events = "Fajr Sunrise Dhuhr Asr Sunset Maghrib Isha".split()
keys = ["id", "date"]


def normalize(s):
    return re.sub("[ـً-ْ ]", "", s.translate(str.maketrans("أإآى", "اااي")))


def cities():
    g = geo()
    t = top(g).copy()
    dropped = g.drop(t.index).copy()
    dropped["reject_reason"] = "outside population rank"
    dropped.loc[dropped.feature != "P", "reject_reason"] = "not populated place"
    dropped.to_csv("data/rejected/geonames.csv.gz", index=False)
    # Reviewed Arabic spellings keyed by GeoNames ID. Similarity never changes an ID.
    approved = {
        360630: "القاهرة",
        361058: "الإسكندرية",
        360995: "الجيزة",
        349076: "شبرا الخيمة",
        358619: "بورسعيد",
    }
    review = []
    for r in t.itertuples():
        target = approved[r.id]
        for a in r.aliases.split(","):
            if re.search("[ء-ي]", a):
                score = SequenceMatcher(None, normalize(a), normalize(target)).ratio()
                review.append(
                    [
                        r.id,
                        a,
                        normalize(a),
                        target,
                        round(score, 3),
                        score >= C["threshold"],
                        a == target,
                    ]
                )
        assert target in r.aliases.split(",")
    pd.DataFrame(
        review,
        columns=[
            "id",
            "candidate",
            "normalized",
            "preferred",
            "score",
            "candidate_pass",
            "selected",
        ],
    ).to_csv("reports/alias_review.csv", index=False)
    t["city_ar"] = t.id.map(approved)
    t = t["id city city_ar lat lon population zone".split()]
    t.to_csv("data/interim/cities.csv", index=False)
    return t, len(g)


def read_api(t):
    rows = []
    for c in t.itertuples():
        for y in C["years"]:
            for m in range(1, 13):
                p = next(R.glob(f"*_{c.id}-{y}-{m:02}.json"))
                for i, a in enumerate(json.loads(p.read_bytes())["data"]):
                    meta = a["meta"]
                    assert (
                        meta["timezone"] == c.zone
                        and meta["method"]["id"] == C["method"]
                    )
                    assert (
                        abs(meta["latitude"] - c.lat) < 0.001
                        and abs(meta["longitude"] - c.lon) < 0.001
                    )
                    rows.append(
                        [
                            c.id,
                            p.name,
                            i,
                            a["date"]["gregorian"]["date"],
                            a["date"]["hijri"]["date"],
                            *[a["timings"].get(k) for k in events],
                        ]
                    )
    return pd.DataFrame(
        rows, columns=["id", "api_file", "record", "date", "hijri", *events]
    )


def clean(raw):
    """Quarantine invalid records before selecting the first valid city-day."""
    x = raw.copy()
    x.date = pd.to_datetime(x.date, format="%d-%m-%Y", errors="coerce")
    h = x.hijri.str.extract(r"^(\d{1,2})-(\d{1,2})-(\d{4})$")
    x[["hijri_day", "hijri_month", "hijri_year"]] = h.astype(float)
    x["reject_reason"] = ""
    for k in events:
        x[k] = x[k].str.extract(
            r"^((?:[01]\d|2[0-3]):[0-5]\d)(?:\s*\([A-Z]+\))?$", expand=False
        )
    x.loc[x[events].isna().any(axis=1), "reject_reason"] = "missing or invalid clock"
    x.loc[
        ~(
            x.hijri_day.between(1, 30)
            & x.hijri_month.between(1, 12)
            & x.hijri_year.notna()
        ),
        "reject_reason",
    ] = "invalid Hijri"
    x.loc[x.date.isna(), "reject_reason"] = "invalid Gregorian"
    ok = x.reject_reason.eq("")
    x.loc[x[ok].index[x[ok].duplicated(keys)], "reject_reason"] = "duplicate city-day"
    bad = x.reject_reason.ne("")
    raw[bad].assign(reject_reason=x.loc[bad, "reject_reason"]).to_csv(
        "data/rejected/api.csv", index=False
    )
    if bad.any():
        logging.warning("Rejected %s", x[bad].reject_reason.value_counts().to_dict())
    x = x[~bad].drop(columns=["reject_reason", "hijri"]).copy()
    for k in ["hijri_day", "hijri_month", "hijri_year"]:
        x[k] = x[k].astype(int)
    x.to_csv("data/interim/times.csv", index=False)
    return x

from cleaning import *


def validate(d, l, h, t):
    """Compare the full city × date grid in both directions before publishing."""
    expected = pd.MultiIndex.from_product(
        [
            t.id,
            [a for y in C["years"] for a in pd.date_range(f"{y}-01-01", f"{y}-12-31")],
        ],
        names=keys,
    )
    actual = pd.MultiIndex.from_frame(d[keys])
    missing = expected.difference(actual)
    missing.to_frame(index=False).to_csv("reports/missing_days.csv", index=False)
    checks = {
        "missing city-days": len(missing),
        "unexpected city-days": len(actual.difference(expected)),
        "duplicate keys": d.duplicated(keys).sum(),
        "null daily rows": d.isna().any(axis=1).sum(),
        "city count": abs(len(t) - C["cities"]),
        "unmatched holidays": (~h.matched).sum(),
        "invalid daylight": (~d.daylight_min.between(1, 1439)).sum(),
        "invalid prayer count": l.groupby(keys).size().ne(5).sum(),
        "duplicate prayer": l.duplicated(keys + ["prayer"]).sum(),
        "Hijri disagreement": d.groupby("date")[
            ["hijri_day", "hijri_month", "hijri_year"]
        ]
        .nunique()
        .gt(1)
        .any(axis=1)
        .sum(),
        "Arabic normalization": int(normalize("إسْكندرية") != "اسكندرية"),
    }
    checks["clock range"] = sum(
        (~d[k].str.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d")).sum() for k in events
    )
    checks["order"] = sum(
        (d[a] > d[b] if a == "Sunset" else d[a] >= d[b]).sum()
        for a, b in zip(events, events[1:])
    )
    checks["UTC round trip"] = sum(
        (
            d[k + "_utc"].dt.tz_convert("Africa/Cairo").dt.strftime("%Y-%m-%d %H:%M")
            != d.date.dt.strftime("%Y-%m-%d") + " " + d[k]
        ).sum()
        for k in events
    )
    lunar = h[h.Hijri_Day.notna()]
    checks["official evidence missing"] = (
        lunar[["Official_Date", "Official_Source"]].isna().any(axis=1).sum()
    )
    checks["lunar day coverage"] = abs(len(lunar) - 9 * len(C["years"]))
    open("reports/validation_report.md", "w", encoding="utf-8").write(
        "|Check|Passed|Failing rows or violations|\n|---|---|---|\n"
        + "".join(f"|{k}|{v==0}|{v}|\n" for k, v in checks.items())
    )
    if any(checks.values()):
        raise ValueError(checks)

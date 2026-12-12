from cleaning import *


def publish(raw, x, d, l, h, n, t, notes):
    """Export both table shapes and regenerate the audit documents."""
    for name, frame in [("calendar", d), ("prayers_long", l)]:
        frame.to_csv("data/final/" + name + ".csv", index=False)
    descriptions = dict(
        id="GeoNames populated place identifier",
        city="GeoNames display name",
        city_ar="Reviewed Arabic alias",
        lat="Latitude in decimal degrees",
        lon="Longitude in decimal degrees",
        zone="IANA time zone",
        population="GeoNames snapshot resident count",
        date="Gregorian local day YYYY-MM-DD",
        weekday="English local weekday",
        holiday="Nominal names separated by | or None",
        rule="Holiday table type and one-based row or None",
        is_holiday="At least one nominal holiday",
        ramadan="Hijri month equals nine",
        daylight_min="Sunset minus sunrise in minutes",
        api_file="Raw monthly JSON filename",
        record="Zero-based data array index",
        prayer="One of five daily prayers",
        local_time="Local prayer HH:MM",
        utc_time="UTC prayer instant",
    )
    for k in events:
        descriptions[k] = k + " local HH:MM"
        descriptions[k + "_utc"] = k + " UTC instant"
    for k in ["day", "month", "year"]:
        descriptions["hijri_" + k] = "AlAdhan Hijri " + k
    pd.DataFrame(
        [
            [name, k, str(f[k].dtype), descriptions[k]]
            for name, f in [("calendar", d), ("prayers_long", l)]
            for k in f
        ],
        columns=["table", "field", "pandas_type", "meaning"],
    ).to_csv("data/final/data_dictionary.csv", index=False)
    profile = "# Quality audit\n"
    for name, f in [
        ("GeoNames", geo()),
        ("Monthly API", raw),
        ("Holiday rules", pd.read_csv("data/interim/rules.csv")),
        ("Calendar", d),
    ]:
        profile += (
            f"\n## {name}\n\n{len(f)} rows, {f.duplicated().sum()} duplicate rows.\n\n"
            + "|Field|Missing|Distinct|Min|Max|\n|---|---|---|---|---|\n"
        )
        for k, s in f.items():
            numeric = pd.api.types.is_numeric_dtype(
                s
            ) or pd.api.types.is_datetime64_any_dtype(s)
            profile += f'|{k}|{s.isna().sum()}|{s.nunique()}|{s.min() if numeric else "—"}|{s.max() if numeric else "—"}|\n'
    open("reports/data_quality_report.md", "w", encoding="utf-8").write(
        profile + "\n![Missing](figures/4.png)\n![Daylight](figures/5.png)\n"
    )
    log = [
        ["scope", "id", "select P by population", n - len(t), n, len(t)],
        [
            "Arabic",
            "aliases",
            "reviewed exact alias",
            len(t),
            geo().loc[t.index[0], "aliases"][:40] + "…",
            t.city_ar.iloc[0],
        ],
        [
            "reject",
            "id,date",
            "invalid or duplicate",
            len(raw) - len(x),
            len(raw),
            len(x),
        ],
        ["date", "date", "day first", len(x), raw.date.iloc[0], x.date.iloc[0]],
        [
            "split",
            "hijri",
            "day month year",
            len(x),
            raw.hijri.iloc[0],
            str(x.iloc[0][["hijri_day", "hijri_month", "hijri_year"]].tolist()),
        ],
    ]
    for k in events:
        log.extend(
            [
                ["clock", k, "strip zone suffix", len(x), raw[k].iloc[0], x[k].iloc[0]],
                [
                    "UTC",
                    k,
                    "localize Africa/Cairo",
                    len(x),
                    x[k].iloc[0],
                    utc_example(d, x, k),
                ],
            ]
        )
    pd.DataFrame(
        log, columns=["step", "column", "rule", "rows_affected", "before", "after"]
    ).to_csv("reports/cleaning_changelog.csv", index=False)
    rules = len(pd.read_csv("data/interim/rules.csv"))
    template = Path("src/readme_template.md").read_text(encoding="utf-8")
    Path("README.md").write_text(
        template.format(
            years=C["years"],
            g=n,
            excluded=n - len(t),
            cities=len(t),
            api=len(raw),
            bad=len(raw) - len(x),
            days=len(d),
            long=len(l),
            rules=rules,
            occ=len(h),
            columns=", ".join(d),
            longcols=", ".join(l),
            notes="\n".join(f"{i}. {s}" for i, s in enumerate(notes, 1)),
        ), encoding="utf-8"
    )


def utc_example(d, x, k):
    return d.loc[(d.id == x.id.iloc[0]) & (d.date == x.date.iloc[0]), k + "_utc"].iloc[
        0
    ]

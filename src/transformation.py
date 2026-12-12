from cleaning import events, keys
import pandas as pd


def minutes(s):
    return s.str[:2].astype(int) * 60 + s.str[3:5].astype(int)


def utc(date, clock, zone):
    """Localize the wall clock on its actual date to apply Egyptian DST rules."""
    wall = pd.to_datetime(
        date.dt.strftime("%Y-%m-%d") + " " + clock, format="%Y-%m-%d %H:%M"
    )
    return wall.dt.tz_localize(
        zone, ambiguous="raise", nonexistent="raise"
    ).dt.tz_convert("UTC")


def transform(d):
    assert d.zone.nunique() == 1
    d["weekday"] = d.date.dt.day_name()
    d["ramadan"] = d.hijri_month.eq(9)
    d["daylight_min"] = minutes(d.Sunset) - minutes(d.Sunrise)
    for k in events:
        d[k + "_utc"] = utc(d.date, d[k], d.zone.iloc[0])
    prayers = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
    long = pd.concat(
        [
            d[keys + ["city", "api_file", "record", k, k + "_utc"]]
            .rename(columns={k: "local_time", k + "_utc": "utc_time"})
            .assign(prayer=k)
            for k in prayers
        ]
    ).sort_values(keys + ["utc_time"])
    return d, long

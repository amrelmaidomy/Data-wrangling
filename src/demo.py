"""Live defense examples using the published table."""

from transformation import utc
import pandas as pd

dates = pd.Series(pd.to_datetime(["2024-01-15", "2024-07-15"]))
print(utc(dates, pd.Series(["04:32", "04:32"]), "Africa/Cairo"))
d = pd.read_csv("data/final/calendar.csv", parse_dates=["date"])
c = d[d.city == "Cairo"].set_index("date")
print(
    c.loc[
        "2024-04-25":"2024-04-27", ["Fajr", "Fajr_utc", "Sunrise", "Sunrise_utc"]
    ].to_string()
)
print(d[d.ramadan].groupby(d.date.dt.year).daylight_min.mean() / 60)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from transformation import minutes
from discovery import C
import pandas as pd


def figures(raw, x, d, h, counts):
    """Generate six pandas plots and their findings from the same data."""
    colors = ["#106b70", "#d68535", "#294766"]
    plt.rcParams.update(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "font.size": 10,
            "axes.prop_cycle": plt.cycler(color=colors),
        }
    )
    notes = []

    def save(ax, title, xlabel, ylabel, note):
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        ax.grid(axis="x" if len(notes) == 3 else "y", alpha=0.18)
        ax.figure.set_size_inches(8, 4.3)
        ax.figure.tight_layout()
        name = f"figures/{len(notes)+1}.png"
        ax.figure.savefig("reports/" + name, dpi=155)
        plt.close(ax.figure)
        notes.append(f"![{title}]({name})\n\n{note}")

    y = C["years"][-1]
    c = (
        d[(d.city == "Cairo") & (d.date.dt.year == y)]
        .set_index("date")[["Sunrise", "Sunset"]]
        .apply(minutes)
    )
    ax = c.plot(lw=2)
    ax.yaxis.set_major_formatter(
        FuncFormatter(lambda v, _: f"{int(v)//60:02}:{int(v)%60:02}")
    )
    save(
        ax,
        f"Cairo sunrise and sunset · {y}",
        "Local date",
        "Cairo time (HH:MM)",
        f"Cairo sunrise ranged from {c.Sunrise.min()//60:02}:{c.Sunrise.min()%60:02} to {c.Sunrise.max()//60:02}:{c.Sunrise.max()%60:02} local time.",
    )
    a = h[h.matched].groupby(["year", "kind"]).date.nunique().unstack()
    save(
        a.plot.bar(rot=0),
        "Holiday dates by calendar rule",
        "Year",
        "Distinct dates within type",
        f"Across the period there were {a.fixed.sum()} fixed and {a.movable.sum()} movable dates. Overlaps count once per type.",
    )
    b = d[d.ramadan].groupby(d.date.dt.year).daylight_min.mean() / 60
    ax = b.plot.bar(rot=0)
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3)
    ax.set_ylim(0, b.max() * 1.14)
    save(
        ax,
        "Mean daylight during Ramadan",
        "Year",
        "Hours per city-day",
        f"Mean daylight changed by {(b.iloc[-1]-b.iloc[0])*60:.1f} minutes from {b.index[0]} to {b.index[-1]}.",
    )
    common = raw.columns.intersection(x.columns)
    miss = (
        pd.DataFrame(
            {"Raw": raw[common].isna().mean(), "Clean": x[common].isna().mean()}
        ).sort_index()
        * 100
    )
    ax = miss.plot.barh()
    ax.set_xlim(0, max(1, miss.max().max() * 1.1))
    if not miss.any().any():
        ax.text(0.35, 0.5, "0% missing in all shared fields", transform=ax.transAxes)
    save(
        ax,
        "Missing values in shared API fields",
        "Missing (%)",
        "Field",
        f"Peak missingness was {miss.Raw.max():.2f}% before and {miss.Clean.max():.2f}% after cleaning.",
    )
    z = pd.DataFrame(
        {
            "Raw": (
                minutes(raw.Sunset.str[:5]) - minutes(raw.Sunrise.str[:5])
            ).reset_index(drop=True),
            "Clean": (minutes(x.Sunset) - minutes(x.Sunrise)).reset_index(drop=True),
        }
    )
    save(
        z.plot.box(),
        "Daylight before and after clock parsing",
        "Processing stage",
        "Minutes per city-day",
        f"Median daylight was {z.Raw.median():g} minutes before and {z.Clean.median():g} after cleaning.",
    )
    a = counts.rename(
        index={
            "both": "Matched",
            "left_only": "Calendar only",
            "right_only": "Holiday only",
        }
    ).sort_index()
    ax = a.plot.bar(rot=0)
    ax.bar_label(ax.containers[0])
    save(
        ax,
        "Calendar and holiday join",
        "Join outcome",
        "Outer join rows",
        f"{counts['both']} city-days matched holidays. Calendar-only rows are ordinary days.",
    )
    open("reports/visualization_notes.md", "w", encoding="utf-8").write("\n\n".join(notes))
    return [s.split("\n")[-1] for s in notes]

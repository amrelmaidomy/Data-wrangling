import pandas as pd


def integrate(x, t, h):
    """Combine overlapping holidays first so each join preserves one city-day."""
    dates = (
        h[h.matched]
        .groupby("date", as_index=False)[["holiday", "rule"]]
        .agg(" | ".join)
    )
    lines = ["# Integration", ""]
    lines.append(f"Official audit by year and rule, many to one. {len(h)} rows preserved, {h.Official_Date.notna().sum()} with lunar evidence, {h.Official_Date.isna().sum()} outside scope.")

    def join(left, right, key):
        audit = left.merge(
            right, on=key, how="outer", validate="many_to_one", indicator=True
        )
        counts = audit._merge.value_counts()
        result = audit[audit._merge != "right_only"].drop(columns="_merge")
        lines.append(
            f"* {key} many to one. Left {len(left)}, right {len(right)}, retained {len(result)}. Outer audit {counts.to_dict()}."
        )
        return result, counts

    a, _ = join(x, t, "id")
    b, counts = join(a, dates, "date")
    lines.append(
        f"\nCollapsed {h.matched.sum()} matching holiday occurrences into {len(dates)} dates before joining. Unmatched rules or occurrences {(~h.matched).sum()}. See holiday_matching.csv."
    )
    open("reports/integration_report.md", "w", encoding="utf-8").write("\n".join(lines))
    b["is_holiday"] = b.holiday.notna()
    b[["holiday", "rule"]] = b[["holiday", "rule"]].fillna("None")
    return b.sort_values(["id", "date"]).reset_index(drop=True), counts

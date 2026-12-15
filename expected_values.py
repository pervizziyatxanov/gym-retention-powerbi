"""Independent pandas benchmark for the supplied single-plan memberships."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
LAST = pd.Timestamp("2026-06-30")
DATES = pd.date_range("2026-01-01", periods=6, freq="MS")


def load():
    data = ROOT / "data"
    subs = pd.read_csv(data / "fact_subscription.csv", parse_dates=["starts_on", "ends_on"])
    visits = pd.read_csv(data / "fact_visit.csv", parse_dates=["visit_date"])
    members = pd.read_csv(data / "dim_member.csv", parse_dates=["joined_on"])
    for dim in ["club", "plan"]:
        members = members.merge(pd.read_csv(data / f"dim_{dim}.csv"), on=f"{dim}_id", validate="m:1")
    return members, subs, visits


def active(subs, day):
    return set(subs.member_id[(subs.starts_on <= day) & (subs.ends_on >= day)])


def month_row(members, subs, visits, month):
    subs = subs[subs.member_id.isin(members.member_id)]
    visits = visits[visits.member_id.isin(members.member_id)]
    first = pd.Timestamp(month)
    last = first + pd.offsets.MonthEnd(0)
    last_end = subs.groupby("member_id").ends_on.max()
    lapsed = ((last_end >= first) & (last_end <= last) & (last_end < LAST)).sum()
    at_start = len(active(subs, first - pd.Timedelta(days=1)))
    current = active(subs, last)
    cutoff = last - pd.Timedelta(days=21)
    established = set(subs.member_id[(subs.starts_on <= cutoff) & (subs.ends_on >= last)])
    seen = set(visits.member_id[(visits.visit_date > cutoff) & (visits.visit_date <= last)])
    return {
        "month": first.strftime("%Y-%m"),
        "active": len(current),
        "new": int(members.joined_on.between(first, last).sum()),
        "lapsed": int(lapsed),
        "lapse_rate": lapsed / at_start if at_start else None,
        "eligible": len(established),
        "at_risk": len(established - seen),
        "risk_share": len(established - seen) / len(established) if established else None,
        "visits": int(visits.visit_date.between(first, last).sum()),
        "monthly_fee_azn": int(members.loc[members.member_id.isin(current), "monthly_fee_azn"].sum()),
    }


def benchmarks():
    members, subs, visits = load()
    months = pd.DataFrame([month_row(members, subs, visits, m) for m in DATES]).set_index("month")
    clubs = pd.DataFrame({name: month_row(group, subs, visits, DATES[-1])
                          for name, group in members.groupby("club_name")}).T.drop(columns="month")
    return months, clubs


def markdown(frame, label):
    keys = ["active", "new", "lapsed", "lapse_rate", "eligible", "at_risk", "risk_share", "visits", "monthly_fee_azn"]
    lines = [f"| {label} | Active | New | Lapsed | Lapse rate | Eligible | At risk | At-risk share | Visits | Fees (AZN) |",
             "|---|" + "---:|" * len(keys)]
    for index, row in frame.iterrows():
        cells = [format(row[k], ".1%" if k in ("lapse_rate", "risk_share") else ",.0f") for k in keys]
        lines.append("| " + " | ".join([index] + cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    months, clubs = benchmarks()
    result = ("# Independent pandas checks\n\n" + markdown(months, "Month")
              + "\n\n## June 2026 by club\n\n" + markdown(clubs, "Club") + "\n")
    (ROOT / "docs" / "expected_values.md").write_text(result, encoding="utf-8")
    print(result)

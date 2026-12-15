"""Star schema CSVs for a four-club fitness chain, 2025 to mid-2026."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(88)
START, END = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-06-30")

clubs = pd.DataFrame({"club_id": [1, 2, 3, 4], "club_name": ["Central", "Harbour", "Hillside", "Station"]})
plans = pd.DataFrame({"plan_id": [1, 2, 3], "plan_name": ["Monthly", "Quarterly", "Annual"],
                      "months": [1, 3, 12], "monthly_fee_azn": [65, 55, 45]})

N = 2400
member_plan = rng.choice([1, 2, 3], N, p=[.5, .3, .2])
joined = START + pd.to_timedelta(rng.integers(0, (END - START).days + 1, N), unit="D")
engagement = rng.gamma(2.2, 1 / 2.2, N)

members = pd.DataFrame({"member_id": np.arange(1, N + 1), "club_id": rng.integers(1, 5, N),
                        "plan_id": member_plan, "joined_on": joined,
                        "age": rng.integers(17, 62, N)})

subs, visits = [], []
for m, eng in zip(members.itertuples(), engagement):
    length = plans.months[m.plan_id - 1]
    start = m.joined_on
    while True:
        end = start + pd.DateOffset(months=int(length)) - pd.Timedelta(days=1)
        subs.append((m.member_id, start, end))
        span = (min(end, END) - start).days + 1
        k = rng.poisson(span / 7 * 1.6 * eng)
        visits += [(m.member_id, start + pd.Timedelta(days=int(x))) for x in rng.integers(0, span, k)]
        renew = min(.93, {1: .72, 3: .66, 12: .55}[int(length)] * (.45 + .55 * min(eng, 1.6)))
        if end >= END or rng.random() > renew:
            break
        start = end + pd.Timedelta(days=1)

subs = pd.DataFrame(subs, columns=["member_id", "starts_on", "ends_on"])
visits = pd.DataFrame(visits, columns=["member_id", "visit_date"]).drop_duplicates().sort_values(["visit_date", "member_id"])

for name, frame in [("dim_club", clubs), ("dim_plan", plans), ("dim_member", members),
                    ("fact_subscription", subs), ("fact_visit", visits)]:
    frame.to_csv(f"data/{name}.csv", index=False)
print(len(members), len(subs), len(visits))

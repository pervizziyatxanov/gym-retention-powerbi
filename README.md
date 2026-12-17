# Membership retention in Power BI

https://github.com/user-attachments/assets/5fc4fba2-616a-42e6-a923-292c49cbe1cd

**Synthetic data** · Four gyms · 2,400 members · January 2025 to June 2026

The [Power BI report](powerbi/Retention.pbip) uses [DAX measures](powerbi/measures.dax) to track membership changes, monthly fees and attendance. The [Power Query scripts](powerbi/queries.pq) load the source CSV files.

On 30 June, 1,041 members held an active subscription. Only 714 had the same subscription for the entire lookback, and **49 of those 714 (6.9%)** had gone 21 days without visiting. Station had the highest absence rate at 8.2% (15 of 183). Check attendance logging and membership freezes before sending reminders.

## Open the report

Extract the repository, open [Retention.pbip](powerbi/Retention.pbip) in a recent Power BI Desktop for Windows and select **Refresh**. The project contains three report pages and an embedded snapshot of the five source CSVs. The [setup guide](powerbi/build.md) explains how to check the figures and save a PBIX.

| Report page | Question | Useful filter |
|---|---|---|
| Membership | How do new memberships and lapses explain the change in active members? | Club or plan |
| Club economics | How much monthly fee revenue do current memberships represent? | Month or plan |
| Attendance | How many established members have stopped visiting? | Club or plan |

The PBIP is editable report source. The report definitions passed Microsoft schema checks and the semantic model loaded in Microsoft's Tabular Object Model. Desktop rendering, data refresh and DAX results still require a Windows check. No compiled PBIX or Desktop screenshots are included.

## Check the numbers independently

![Python chart of absence rates from January to June and across clubs](docs/overview.png)

[The pandas benchmarks](docs/expected_values.md) include monthly totals and a club breakdown. The chart above is generated in Python. Run these commands in the repository root with Python 3.10 or newer.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python expected_values.py
python dashboard.py
```

## Definitions and limits

- **Active** counts members covered on the last visible day. New members, lapses and visits refer to that day's calendar month through the selected date.
- **Lapsed** means the member's last known subscription ended during the month and before 30 June. A subscription ending on 30 June still covers that day. Renewal history is continuous in this simulation.
- **Lapse rate** divides lapses by active members at the end of the previous month. The ratio is blank when the denominator is zero.
- **At risk** counts eligible members with no visit on any of the 21 dates ending on the snapshot date. A new contract restarts eligibility, even for an existing member. The measure flags inactivity and does not estimate a probability of cancellation.
- **Monthly fee run rate** sums active members by plan times each plan's monthly fee. Billing dates and collections are unavailable.

[Measure definitions](powerbi/measures.dax) · [Power Query](powerbi/queries.pq) · [Verification queries](powerbi/checks.dax)

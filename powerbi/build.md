# Open and verify the report

1. Extract the ZIP to a short Windows path. Keep the PBIP, Report and SemanticModel folders together. Use an up-to-date Power BI Desktop for Windows. If needed, in **File → Options and settings → Options → Preview features**, enable the Power BI project and enhanced report format (PBIR) options available in that version, then restart.
2. Open **Retention.pbip**. Choose **Home → Refresh** to load the model. The five CSV snapshots are compressed into the model's M partitions. The calendar is generated in M. All source rows are synthetic.
3. With filters cleared, compare Membership to 1,041 active, 165 new, 113 lapsed and 11.4% lapse rate. In Club economics, select June 2026 and check 56,175 AZN and 6,878 visits. In Attendance, select Station and check 15 at risk out of 183 eligible.
4. For a broader check, run each query in [checks.dax](checks.dax) in DAX Query View. Compare the results with the [independent calculations](../docs/expected_values.md).
5. After validation, use **Save As** to create a PBIX and capture each report page in Desktop. Include the data date and filter state in any published images.

## Model

All five relationships are active and filter in one direction from the one side to the many side.

| One | Many |
|---|---|
| dim_club[club_id] | dim_member[club_id] |
| dim_plan[plan_id] | dim_member[plan_id] |
| dim_member[member_id] | fact_subscription[member_id] |
| dim_member[member_id] | fact_visit[member_id] |
| Date[Date] | fact_visit[visit_date] |

The calendar is a date dimension with a date key and a YYYY-MM text column. Subscription intervals and join dates use explicit cutoffs in the measures. The final visible date drives all cards. With no month selected, cards show June 2026. Monthly visuals evaluate the last visible date in each month.

The at-risk calculation collects member IDs from eligible subscriptions, then subtracts IDs with visits in the trailing 21 days using DAX EXCEPT. Each set inherits club and plan filters. Removing the calendar filter for visits preserves days in the previous month if the window crosses a month boundary.

## Refresh the source snapshot

The released project is self-contained. For another copy of the same schema and reporting window, edit the CSVs in `data/` or rebuild the synthetic sample with `python build_data.py`. To change the date range, update the calendar and cutoff in both the model and benchmarks. Keep one plan and club per member, continuous contracts and a unique visit per member per day.

Run `python build_model.py` in the repository root to regenerate the model from [queries.pq](queries.pq), [measures.dax](measures.dax) and the local CSVs. It replaces `Retention.SemanticModel/model.bim`, including any direct model edits made in Desktop. Back up such edits first. The report pages are unaffected. Run the tests, regenerate the Python benchmarks and refresh Desktop.

For manual Power Query imports, the readable query template uses a DataFolder text parameter ending with a backslash. The generated PBIP substitutes embedded CSV content for that file reference. No parameter setup is required for the packaged project.

## Verification scope

- The PBIP descriptor, PBIR report files and semantic model descriptor passed validation against their referenced Microsoft JSON schemas.
- Microsoft Analysis Services TOM 19.120.4 deserialized and reserialized the model at compatibility level 1600 in Power BI mode. It found six tables, five relationships and eleven measures.
- Python tests verify the snapshot, keys, reported club totals and visual field references. Those checks do not execute the M imports or DAX engine. Refresh and compare the Desktop results before relying on them.

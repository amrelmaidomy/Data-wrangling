# Defense practice

Run `python src/demo.py` from the project root.

1. In cleaning.clean the anchored expression captures HH:MM and discards the bracketed suffix. In transformation.utc combine it with the local date and use the IANA zone. 04:32 becomes 02:32 UTC in winter and 01:32 UTC in summer.
2. Compare Cairo on April 25 and 26, 2024. The local clock jumps forward by roughly an hour while UTC follows the smaller seasonal change. The time-zone database determines the transition.
3. In scraping.expand, read the day range and Hijri month from the second table, then select corresponding API days. Sham El Nessim follows Orthodox Easter. Inspect start_delta_days in the matching report.
4. In validation.validate, subtract the observed keys from the complete city × date product, check the reverse difference and test duplicates separately. A count alone could conceal a missing day and a repeated day.
5. The long table supports grouping by prayer and joining individual events. The wide table simplifies comparing two times on the same day and attaching holidays once.
6. Compare the annual Ramadan means printed by the demo. Ramadan moved earlier toward winter in this period, shortening average daylight. The chart averages all five cities equally.

For a trace, use the final notebook cell. Look up the source filename in MANIFEST.csv and compare the original timings with the clock and UTC steps in the change log. Follow each holiday rule back to its table row.

## Official comparison in V4
Run through src/official.py. For 2025 Shawwal, article 10089 gives 31 March. AlAdhan gives 30 March. Show the three rows in reports/holiday_discrepancies.csv. For Mawlid 2023, 16 September plus eleven days is 27 September. The secondary library differs, but official lunar evidence agrees with AlAdhan.

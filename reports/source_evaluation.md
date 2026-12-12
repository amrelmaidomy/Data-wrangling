# Source evaluation

|Source|Reliability|Readability and cleaning|Longevity|
|---|---|---|---|
|GeoNames|Community gazetteer, population dates vary|Read EG.txt using the 19 fields in the bundled readme. Review script variants.|Dump changes regularly. Retain ZIP and attribution under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).|
|AlAdhan|Method 5, Egyptian General Authority of Survey parameters. Calculated, not a mosque timetable.|Monthly JSON combines labelled clocks and HJCoSA dates. Verify coordinates, method and zone.|Versioned API can change calculations. Keep every response.|
|Wikipedia contributors|Editable summary of nominal holidays|Two HTML tables with citation markers, ranges and mixed calendars|Selectors may change. Preserve HTML and [attribution and licensing](https://en.wikipedia.org/wiki/Public_holidays_in_Egypt) under CC BY-SA.|
|python-holidays Egypt|Secondary reference only. See [country implementation](https://github.com/vacanza/holidays/blob/dev/holidays/countries/egypt.py).|Compare first religious dates with observed=False. Positive delta means the API starts later. Blank means no comparison.|Pin the package. Reference dates may reflect leave rules. Verify discrepancies against primary announcements before operational use.|

For V3 the scraper fetched and checked Wikipedia robots.txt before requesting the holiday page with a descriptive agent and the authorized contact from CONTACT_EMAIL. Both snapshots and their UTC retrieval times are in MANIFEST.csv. The original V2 page is excluded from V3. The robots file is a policy document with zero dataset rows. Offline processing uses the saved HTML only.

## V4 verification
Egyptian Dar al-Ifta publishes dated Arabic crescent announcements. The 12 primary sources indexed in ifta.csv are cached alongside their robots policy. The parser removes vocalization and extracts the declared first day, checking the year and month. Wording changes can break parsing. Keep the hashed snapshots. New years require new article links and parser tests. The dates establish lunar month starts, not employer closure periods.

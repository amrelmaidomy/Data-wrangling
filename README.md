# Egypt Calendar, Holidays & Prayer Times · Project 25

Helwan National University · Faculty of Computer Science and Artificial Intelligence  
Data Science · Data Wrangling · V4

## 1. Question
How do prayer times and daylight vary across Egypt’s five largest populated places in [2023, 2024, 2025]?  
Which local dates coincide with Ramadan and nominal public holidays?

## 2. Sources
[GeoNames EG.zip](https://download.geonames.org/export/dump/EG.zip) supplies headerless places and mixed-language aliases. [AlAdhan](https://aladhan.com/prayer-times-api) supplies monthly clocks with suffixes and calculated Hijri dates. [Wikipedia](https://en.wikipedia.org/wiki/Public_holidays_in_Egypt) mixes fixed and religious rules. Dar al-Ifta supplies the official lunar month starts through the 12 links in ifta.csv. See [evaluation](reports/source_evaluation.md) for reuse, limitations and the secondary comparison.

## 3. How to run
On Windows double-click RUN_WINDOWS.cmd from the extracted folder with Python 3.11 or 3.12 installed. For manual setup use Python 3.12 in a fresh virtual environment. No API key is needed.

```sh
python -m pip install -r requirements.txt
python src/pipeline.py
```

Default mode verifies every SHA-256 digest before offline processing. Use `python src/pipeline.py --verify` for hashes alone. In a separate copy with an empty data/raw directory, set CONTACT_EMAIL to the team’s public contact and use `python src/pipeline.py --download` for collection. The --sample option prints ten API records from the first month, downloading that month and GeoNames only if absent. Keep cached snapshots intact. Change years in config.yaml to rerun a subset. A new city requires an alias review.

## 4. Row counts
* GeoNames supplied 35031 rows. We excluded 35026 out-of-scope records and retained 5 cities.
* AlAdhan supplied 5480 records. We rejected 0 and retained 5480 city-days. Five prayers per day yield 27400 rows.
* Both Wikipedia tables supplied 12 rules. All were retained and expanded to 51 occurrences before grouping overlaps. These enrich existing days.

**Calendar columns** — id, api_file, record, date, Fajr, Sunrise, Dhuhr, Asr, Sunset, Maghrib, Isha, hijri_day, hijri_month, hijri_year, city, city_ar, lat, lon, population, zone, holiday, rule, is_holiday, weekday, ramadan, daylight_min, Fajr_utc, Sunrise_utc, Dhuhr_utc, Asr_utc, Sunset_utc, Maghrib_utc, Isha_utc.

**Long columns** — id, date, city, api_file, record, local_time, utc_time, prayer.

Trace any row with api_file and record in the JSON data array, id in EG.txt and rule in data/interim/rules.csv. Review the [change log](reports/cleaning_changelog.csv) and [dictionary](data/final/data_dictionary.csv).

## 5. Key cleaning decisions
1. Rank populated places by snapshot population to avoid mixing cities and administrative regions.
2. Review Arabic candidates at similarity 0.80 to allow spelling variants. Use only approved aliases and join by ID to avoid false matches.
3. Quarantine invalid required dates or clocks and subsequent duplicate keys. Never interpolate worship times. Missing days stop publication.
4. Parse Gregorian dates day first. Keep Hijri parts separate because their months follow a lunar calendar.
5. Localize each clock with Africa/Cairo before UTC conversion so summer time follows the date.
6. Use the holiday tables’ full ranges. Calculate Sham El Nessim from Orthodox Easter and combine overlapping names to preserve one row per city-day.
7. Mark ordinary days with a false flag and the text None. Preserve source dates when the independent comparison differs.

## 6. Figures
[View the six figures and notes](reports/visualization_notes.md).

1. Cairo sunrise ranged from 05:19 to 07:07 local time.
2. Across the period there were 21 fixed and 30 movable dates. Overlaps count once per type.
3. Mean daylight changed by -39.6 minutes from 2023 to 2025.
4. Peak missingness was 0.00% before and 0.00% after cleaning.
5. Median daylight was 731 minutes before and 731 after cleaning.
6. 250 city-days matched holidays. Calendar-only rows are ordinary days.

## 7. Limitations
The calendar estimates observances. Government leave, Thursday substitutions and moon sightings may differ. The [official audit](reports/official_review.md) compares Hijri observances with Egyptian Dar al-Ifta month starts. The calendar retains API dates. Paid leave is outside this comparison. Daylight measures sunrise to sunset. Fasting begins earlier at Fajr. Population is a single snapshot. 

## 8. Team roles

|Member and guide|Student ID|Responsibility|Code and configuration|
|---|---|---|---|
|[Ezzeldean Adel Hassan Mohamed](guides/01_Ezzeldean.md)|931230183|Transformation & visualization|transformation.py (utc, transform), figures.py (figures)|
|[Ali Ashraf Awad Gaafar](guides/02_Ali.md)|931250601|Discovery & profiling|discovery.py (geo, top, digest), publishing.py (profile in publish)|
|[Abdullah Ahmed Abdullah](guides/03_Abdullah.md)|931250560|API & integration|discovery.py (download, cache), cleaning.py (read_api), integration.py (integrate)|
|[Amr Khaled Abou El Fotouh](guides/04_Amr.md)|931230204|Scraping & text processing|scraping.py (scrape, parse, expand), cleaning.py (normalize)|
|[Zeyad Emad Mabrouk](guides/05_Zeyad.md)|931250581|Data cleaning|cleaning.py (cities, clean), publishing.py (change log in publish)|
|[Amr Khaled Kotb](guides/06_Amr.md)|931230205|Validation & publishing|validation.py (validate), pipeline.py (verify, run), publishing.py (exports), config.yaml, schedule.md|

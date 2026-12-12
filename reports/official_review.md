# Egyptian lunar observances · 2023–2025

The API matched 11 of 12 occasion starts and 24 of 27 individual rule days. Three mismatches reflect one shifted Eid, not three separate incidents.

|Occasion|API start|Egyptian lunar start for the occasion|Evidence|
|---|---|---|---|
|Mawlid 2023|27 Sep|27 Sep|[Dar al-Ifta 8906](https://www.dar-alifta.org/ar/Articles/Details/8906/بيان-دار-الإفتاء-المصرية-حول-رؤية-هلال-شهر-ربيع-الأول-لعام-1445هـ) sets 1 Rabi I on 16 September. Day 12 is 11 days later. The secondary package lists 28 September. Its reason is unverified.|
|Eid al-Fitr 2025|30 Mar|31 Mar|[Dar al-Ifta 10089](https://www.dar-alifta.org/ar/Articles/Details/10089/بيان-دار-الإفتاء-المصرية-حول-رؤية-هلال-شهر-شوال-لعام-1446هـ) sets 1 Shawwal on 31 March. The three rule days run through 2 April.|

In holiday_matching.csv, Calculated_Date preserves the API-based date. Official_Date equals Month_Start plus Hijri_Day minus one day. Difference_Days is calculated minus official. A negative value means the API is earlier. Official_Source links to the primary announcement. Match_Status describes this comparison. The field matched only indicates that the date exists in the calendar. reference_start and start_delta_days describe the separate python-holidays comparison.

The 21 fixed and 3 Orthodox-derived days are outside Hijri scope. No paid-leave schedule is inferred. The daily dataset and charts retain nominal dates. See official_evidence.csv for normalized Arabic excerpts and snapshot filenames. The discrepancy CSV isolates affected rule days.

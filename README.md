# Clinical Trial Intelligence
**Yojak Choubisa · Python / SQLite / Jupyter / JavaScript**

[Open the live dashboard](https://yojakdev.github.io/clinical-trial-intelligence/dashboard.html) · [Download the interactive dashboard](https://github.com/yojakdev/clinical-trial-intelligence/raw/refs/heads/main/dashboard.html) · [Notebook](study.ipynb) · [Results](summary.csv)

How often did results appear on ClinicalTrials.gov within 365 elapsed days of primary completion, by lead sponsor class?

**292 of 4,213 (6.93%)** posted in days 0 through 365. OTHER had 190/2,270 (8.37%) and INDUSTRY 78/1,734 (4.50%). OTHER is a broad registry category. The gap persisted in each calendar year, ranging from 2.33 to 5.37 percentage points using displayed rates. Differences may reflect trial mix, geography, reporting obligations or selection. No causal inference.

## Open or reproduce
Use Code > Download ZIP and extract it, or save the standalone dashboard above. Double-click **dashboard.html** offline. Choose a completion year and sponsor. The cards recalculate from trial rows. Reset both menus to All for the pooled result. Empty selections show a dash for undefined statistics.

From this folder, Python 3.10+ with SQLite, tested on 3.12. No pip packages needed for the core.

```sh
python -m unittest -v
python analysis.py
# Optional notebook
python -m pip install jupyterlab ipykernel
python -m jupyterlab study.ipynb
```

Select Python 3 and Run All. The notebook loads the snapshot independently. analysis.py rebuilds detail.csv, summary.csv and dashboard.html in place from cohort.csv, provenance.json, metrics.sql and template.html. Keep edits in the template. The median aggregate is registered by analysis.connect() before querying the SQL views. CSV blanks represent NULL. No server, keys or patient-level data required.

## Frozen study population
[Official API](https://clinicaltrials.gov/data-api/api) · [Field structure](https://clinicaltrials.gov/data-api/about-api/study-data-structure) · [Terms](https://clinicaltrials.gov/about-site/terms-conditions)

Source ClinicalTrials.gov, National Library of Medicine. Public v2 studies endpoint, API 2.0.5, registry data timestamp 2026-12-22T10:00:05, retrieved 2026-12-25 UTC. Use the registry date as cutoff. This is an independent analysis of selected registry fields. Registry records can change. See [ClinicalTrials.gov](https://clinicaltrials.gov/) for current records. Data supplied by study record managers may contain third-party rights. The source terms apply to all derived files. No NLM or U.S. government endorsement is implied. This analysis is for educational use only.

* Seven response pages, no sampling. This repository distributes a derived analytical cohort with public NCT keys for traceability, lead sponsor classes and event dates. Raw API pages and pagination tokens are omitted. provenance.json records the query, version, retrieval time, exclusion counts and cohort digest. Offline tests verify the included cohort. Exclusions are recorded from the original run and can be recomputed on a new pull via load_raw. Optional fresh pull with curl on PATH and internet via `python fetch.py new_snapshot` then `python -c "from analysis import load; from pathlib import Path; db,a=load(Path('new_snapshot')); print(a); print([dict(r) for r in db.execute('select * from summary')])"`. Use a new folder each time. Frozen tests target only the included snapshot.
* 6,088 unique completed interventional candidates with Phase 2 and primary completion in 2021-23. Exclude 1,706 non-standalone phases then 145 month-only actual dates. Keep 4,237 full actual primary dates. No status/type failures. Missing lead class remains UNKNOWN. Duplicate IDs, corrupted pages or incomplete totals halt analysis.
* First public results posting minus primary completion, calendar days. Exclude 24 negative intervals from the main rate because the event preceded time zero. If already public counts as success, 316/4,237 = 7.46%. Negative values remain in detail for audit. No assumptions about why dates are reversed.
* Of 4,213 evaluable records, 292 posted in window, 1,985 later, 1,936 had no posting observed. Unposted time is right-censored at cutoff. All have 365 days of follow-up so each contributes zero to this binary measure. An earlier censor would contribute NULL. No post by cutoff does not mean never posted.

## Sponsor results
Both median columns are days on the same subset with completion <= submission <= posting. Unposted counts are at cutoff.

|Class|In window / evaluable|%|Unposted|Pairs|To submit|Submit to post|
|---|---:|---:|---:|---:|---:|---:|
|OTHER|190 / 2270|8.37|1224|1043|365|75|
|INDUSTRY|78 / 1734|4.50|629|1104|379|60|
|NIH|19 / 91|20.88|1|90|358|66.5|
|OTHER_GOV|0 / 59|0|57|2|360.5|623.5|
|NETWORK|2 / 40|5.00|17|23|363|91|
|FED|3 / 16|18.75|7|9|324|143|
|INDIV|0 / 2|0|1|1|365|89|
|UNKNOWN|0 / 1|0|0|1|952|99|

Among 2,301 posted records, 27 had submission before completion and one had posting before submission. The remaining 2,273 pairs had medians of **366 and 68 days**. Within those pairs 1,127 submitted by day 365 but just 289 posted in-window. Three other in-window postings lacked ordered intervals. Stage medians cannot be added to estimate a median total.

Submission means first results submission, regardless of quality review. A posting interval can include revisions and review. These fields cannot attribute delay. The extract has no submission-only rows, so it cannot measure pending submissions. Older cohorts have more time to enter the paired sample. Current completed status, missing date precision and small groups limit generalization. Registry posting is distinct from journal publication. The fixed window is descriptive and does not establish legal compliance. No predictive model.

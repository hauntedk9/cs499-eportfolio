# CS 340 MongoDB database enhancement

The original `animal_shelter.py` CRUD source is preserved as `animal_shelter_ORIGINAL.py`.
`animal_analytics.py` is an additive database layer building on the original MongoDB schema (`aac.animals`). It adds allowlisted query construction, escaped literal matching, bounded reads, aggregation summaries for breed / animal type / sex, missing-value labels, optional indexes, query-plan inspection and environment-based credentials.

Install `pip install pymongo` to connect to MongoDB; set `MONGODB_URI`, optionally `MONGODB_DB` and `MONGODB_COLLECTION`. Set the account to read-only when using just analytics, and use readWrite only for designated administrative tasks. Do not publish credentials.

Tests (fake collection, no database needed): `python -m unittest discover -s tests -v` from this directory.

**Important:** Actual MongoDB explain performance before/after index creation was not measured because no local dataset/server was supplied. Run against the authorized environment, record executionStats, and do not claim index benefits without measurements. This is separate from the saved-filter UI design enhancement.

### Live index comparison
On a disposable or authorized test database, run `python compare_indexes.py --breed "Labrador Retriever Mix"` to inspect the baseline. To create candidate indexes and compare, run with `--create-indexes` using a separately authorized account with index creation permission. Existing indexes are reported; use a clean test collection for a true unindexed baseline. Case-insensitive regex filters may not benefit from ordinary indexes; compare documents and keys examined, not just elapsed time. No indexes are removed automatically. The script has not been exercised against a live server.

The original dashboard notebook and dataset are not included because they were not recovered. The original CRUD source is unchanged. Rescue-type reports and dashboard widgets remain follow-up work. The final enhancement adds age-range aggregation and a JSON report command. The milestone-four analytics source is retained separately for comparison.

## Final revision

Run `python report.py --animal-type Dog` after configuring MONGODB_URI. The report groups by breed, animal type, sex upon outcome, and age bands (0–25, 26–51, 52–259, and 260+ weeks; unknown for missing, nonnumeric, or negative values). The age bands are illustrative reporting choices. Boolean limits are rejected. Fourteen unit tests passed using fake collections; no live aggregation or index performance has been verified.

## Final revision

Run `python report.py --animal-type Dog` after configuring MONGODB_URI. The report groups by breed, animal type, sex upon outcome, and age bands (0–25, 26–51, 52–259, and 260+ weeks; unknown for missing, nonnumeric, or negative values). The age bands are illustrative reporting choices. Boolean limits are rejected. Fourteen unit tests passed using fake collections; no live aggregation or index performance has been verified.

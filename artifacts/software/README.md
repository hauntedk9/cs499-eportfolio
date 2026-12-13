# CS 499 Milestone Two — Software Engineering and Design

## Provenance and limitations
This enhancement is based on the **actual CS 340 Grazioso Salvare Animal Shelter project**. The original `animal_shelter.py` from earlier SNHU coursework has been recovered and preserved unchanged in `original_source/animal_shelter.py`. The original dashboard notebook (`ProjectTwoDashboard.ipynb`) could not be located, so `app.py` is a newly developed dashboard implementation rather than a line-by-line modification of the old notebook. The enhanced modules implement the planned separation of presentation, service, and repository responsibilities; they are not a direct refactor of every original CRUD method. Add the unmodified original notebook if it becomes available before submitting.

## Enhancements
- Three distinct responsibilities: Dash presentation (`app.py`), service (`shelter/service.py`), and Mongo/in-memory repositories (`shelter/repository.py`).
- Typed, allowlisted breed, species, sex, and age filters with actionable validation messages.
- Local named preset save/load, constrained names, capped preset count, atomic file replacement.
- Graceful empty results and sanitized database failure messages; responsive table plus geographic map when coordinates exist.
- Unit tests for successful and empty searches, invalid input, escaped regex, presets, and backend failure.

## Setup
Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8050 . If `MONGO_URI` is absent, the app uses four **synthetic demo records** from `shelter/demo_data.py` — not authentic shelter records. Set `MONGO_URI`, `MONGO_DATABASE`, and `MONGO_COLLECTION` via environment variables to use MongoDB. Ensure the MongoDB schema has the field names used in `shelter/repository.py`; validate this against your actual dataset. Never commit credentials. Use a read-only MongoDB role for the dashboard's animal collection; presets are currently saved to a local JSON file.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Evidence and known tradeoffs
- The architecture keeps Dash UI concerns separate from validation, orchestration, and persistence. More modules add minor complexity, but improve testability and maintenance.
- Repository results are limited to 500 rows to bound payload size; pagination occurs in the browser for those returned rows. This is not complete server-side pagination.
- Search uses MongoDB regex for substring breed matching, which may be slower on a large dataset; indexing/aggregation belongs to the later **database enhancement**, not this milestone.
- Local presets are suitable for a single-user demo, not multi-user production use. A deployed app would need authenticated, per-user server-side storage and authorization.
- Map coordinates may be missing or inaccurate; those records remain in the table but are omitted from the map.
- Tests cover pure business logic without requiring Dash or a live database. Live MongoDB integration and browser interaction should be verified in your environment.

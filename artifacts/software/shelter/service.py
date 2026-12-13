"""Business logic and safe error translation independent of Dash."""
from dataclasses import dataclass, field
from .filters import AnimalFilters, FilterValidationError

@dataclass
class SearchResult:
    rows: list = field(default_factory=list)
    message: str = ""
    error: bool = False

class AnimalService:
    def __init__(self, repository):
        self.repository = repository

    def search(self, **values):
        try:
            criteria = AnimalFilters.from_values(**values)
            rows = self.repository.search(criteria)
        except FilterValidationError as exc:
            return SearchResult(message=str(exc), error=True)
        except Exception:
            # Do not expose connection strings, credentials, or stack traces in the UI.
            return SearchResult(message="Search is temporarily unavailable. Check the database connection and try again.", error=True)
        if not rows:
            return SearchResult(message="No matching animals. Try widening your filters.")
        return SearchResult(rows=rows, message=f"Found {len(rows)} matching animal(s) (up to 500 shown).")

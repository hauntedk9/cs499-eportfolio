"""Allowlisted, typed search criteria shared across UI and data access."""
from dataclasses import asdict, dataclass
from typing import Optional

ALLOWED_SEX = {"", "Intact Male", "Neutered Male", "Intact Female", "Spayed Female", "Unknown"}

class FilterValidationError(ValueError):
    """An actionable error for a user-supplied filter."""

@dataclass(frozen=True)
class AnimalFilters:
    breed: str = ""
    animal_type: str = ""
    sex_upon_outcome: str = ""
    min_age_weeks: Optional[int] = None
    max_age_weeks: Optional[int] = None

    @classmethod
    def from_values(cls, breed="", animal_type="", sex_upon_outcome="", min_age_weeks=None, max_age_weeks=None):
        breed = str(breed or "").strip()
        animal_type = str(animal_type or "").strip()
        sex = str(sex_upon_outcome or "").strip()
        if len(breed) > 80 or len(animal_type) > 40:
            raise FilterValidationError("Breed and animal type must be no longer than 80 and 40 characters.")
        if sex not in ALLOWED_SEX:
            raise FilterValidationError("Select a valid sex/outcome value.")
        def age(value, label):
            if value is None or value == "":
                return None
            if isinstance(value, bool) or not str(value).strip().isdigit():
                raise FilterValidationError(f"{label} must be a whole number of weeks.")
            value = int(value)
            if value > 1500:
                raise FilterValidationError(f"{label} must be no more than 1500 weeks.")
            return value
        low, high = age(min_age_weeks, "Minimum age"), age(max_age_weeks, "Maximum age")
        if low is not None and high is not None and low > high:
            raise FilterValidationError("Minimum age cannot exceed maximum age.")
        return cls(breed, animal_type, sex, low, high)

    def as_dict(self):
        return asdict(self)

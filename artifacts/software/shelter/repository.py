"""Data-access adapters; Mongo query is built solely from explicit fields."""
import re
from .filters import AnimalFilters

FIELDS = {"animal_id": 1, "name": 1, "animal_type": 1, "breed": 1, "sex_upon_outcome": 1,
          "age_upon_outcome_in_weeks": 1, "location_lat": 1, "location_long": 1, "_id": 0}


def build_query(criteria: AnimalFilters):
    query = {}
    if criteria.breed:
        query["breed"] = {"$regex": re.escape(criteria.breed), "$options": "i"}
    if criteria.animal_type:
        query["animal_type"] = {"$regex": "^" + re.escape(criteria.animal_type) + "$", "$options": "i"}
    if criteria.sex_upon_outcome:
        query["sex_upon_outcome"] = criteria.sex_upon_outcome
    ages = {}
    if criteria.min_age_weeks is not None:
        ages["$gte"] = criteria.min_age_weeks
    if criteria.max_age_weeks is not None:
        ages["$lte"] = criteria.max_age_weeks
    if ages:
        query["age_upon_outcome_in_weeks"] = ages
    return query

class MongoAnimalRepository:
    def __init__(self, collection):
        self.collection = collection

    def search(self, criteria: AnimalFilters, limit=500):
        return list(self.collection.find(build_query(criteria), FIELDS).limit(limit))

class MemoryAnimalRepository:
    """Deterministic example data so a MongoDB server is not needed to demo the UI."""
    def __init__(self, records):
        self.records = list(records)

    def search(self, criteria: AnimalFilters, limit=500):
        results = []
        for rec in self.records:
            if criteria.breed and criteria.breed.casefold() not in str(rec.get("breed", "")).casefold():
                continue
            if criteria.animal_type and criteria.animal_type.casefold() != str(rec.get("animal_type", "")).casefold():
                continue
            if criteria.sex_upon_outcome and criteria.sex_upon_outcome != rec.get("sex_upon_outcome"):
                continue
            age = rec.get("age_upon_outcome_in_weeks")
            if criteria.min_age_weeks is not None and (not isinstance(age, (int, float)) or age < criteria.min_age_weeks):
                continue
            if criteria.max_age_weeks is not None and (not isinstance(age, (int, float)) or age > criteria.max_age_weeks):
                continue
            results.append(dict(rec))
            if len(results) >= limit:
                break
        return results

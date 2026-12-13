"""CS 340 database enhancement: allowlisted filters, safe config, and grouped analytics."""
from __future__ import annotations
import os
import re
from dataclasses import dataclass
from typing import Any, Mapping

ALLOWED_GROUP_FIELDS = frozenset({"animal_type", "breed", "sex_upon_outcome"})
ALLOWED_FILTER_FIELDS = frozenset({"animal_type", "breed", "sex_upon_outcome"})

@dataclass(frozen=True)
class SearchOptions:
    filters: Mapping[str, str]
    limit: int = 200


def build_match(filters: Mapping[str, str]) -> dict[str, Any]:
    if not isinstance(filters, Mapping):
        raise ValueError("Filters must be a mapping")
    if set(filters) - ALLOWED_FILTER_FIELDS:
        raise ValueError("Unknown filter field")
    result: dict[str, Any] = {}
    for field, value in filters.items():
        if not isinstance(value, str) or not (1 <= len(value.strip()) <= 80):
            raise ValueError("Filter values must be nonempty text up to 80 characters")
        # Literal case-insensitive equality; escape regex metacharacters.
        result[field] = {"$regex": "^" + re.escape(value.strip()) + "$", "$options": "i"}
    return result


def summary_pipeline(filters: Mapping[str, str], group_field: str, top_n: int = 10) -> list[dict[str, Any]]:
    if group_field not in ALLOWED_GROUP_FIELDS:
        raise ValueError("Unsupported group field")
    if type(top_n) is not int or not 1 <= top_n <= 50:
        raise ValueError("top_n must be between 1 and 50")
    return [
        {"$match": build_match(filters)},
        {"$group": {"_id": {"$ifNull": ["$" + group_field, "Unknown"]}, "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id": 1}},
        {"$limit": top_n},
    ]


AGE_FIELD = "age_upon_outcome_in_weeks"


def age_summary_pipeline(filters: Mapping[str, str]) -> list[dict[str, Any]]:
    """Group numeric, nonnegative ages into explicitly documented reporting bands."""
    age = "$" + AGE_FIELD
    bucket = {"$switch": {"branches": [
        {"case": {"$lt": [age, 26]}, "then": "0-25 weeks"},
        {"case": {"$lt": [age, 52]}, "then": "26-51 weeks"},
        {"case": {"$lt": [age, 260]}, "then": "52-259 weeks"},
    ], "default": "260+ weeks"}}
    group = {"$cond": [
        {"$and": [{"$isNumber": age}, {"$gte": [age, 0]}]}, bucket, "Unknown"
    ]}
    return [
        {"$match": build_match(filters)},
        {"$group": {"_id": group, "count": {"$sum": 1}}},
        {"$sort": {"count": -1, "_id": 1}},
    ]


class AnimalAnalytics:
    def __init__(self, collection: Any):
        self.collection = collection

    def search(self, options: SearchOptions) -> list[dict[str, Any]]:
        if type(options.limit) is not int or not 1 <= options.limit <= 1000:
            raise ValueError("Search limit out of range")
        # Exclude Mongo's ObjectId; avoid returning unlimited results.
        return list(self.collection.find(build_match(options.filters), {"_id": 0}).limit(options.limit))

    def summarize(self, filters: Mapping[str, str], group_field: str, top_n: int = 10) -> list[dict[str, Any]]:
        return list(self.collection.aggregate(summary_pipeline(filters, group_field, top_n)))

    def summarize_ages(self, filters: Mapping[str, str]) -> list[dict[str, Any]]:
        return list(self.collection.aggregate(age_summary_pipeline(filters)))

    def create_indexes(self) -> list[str]:
        # Equality match patterns; index utility depends on real workload and cardinality.
        return [self.collection.create_index([(field, 1)]) for field in sorted(ALLOWED_FILTER_FIELDS)]

    def explain_search(self, filters: Mapping[str, str]) -> dict[str, Any]:
        return self.collection.find(build_match(filters)).explain()


def connect_from_env():
    """Requires external MongoDB service. No credentials are shipped in the project."""
    from pymongo import MongoClient
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        raise RuntimeError("Set MONGODB_URI before connecting to the database")
    client = MongoClient(uri, serverSelectionTimeoutMS=3000)
    client.admin.command("ping")
    return client[os.environ.get("MONGODB_DB", "aac")][os.environ.get("MONGODB_COLLECTION", "animals")]

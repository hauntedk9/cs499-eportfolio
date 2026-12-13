"""Generate a JSON report with MongoDB analytics using an authorized read-only account."""
import argparse
import json
from animal_analytics import AnimalAnalytics, connect_from_env


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--animal-type')
    parser.add_argument('--breed')
    parser.add_argument('--sex-upon-outcome')
    args = parser.parse_args()
    filters = {k: v for k, v in vars(args).items() if v is not None}
    collection = connect_from_env()
    try:
        analytics = AnimalAnalytics(collection)
        report = {field: analytics.summarize(filters, field) for field in ('breed', 'animal_type', 'sex_upon_outcome')}
        report['age_bands'] = analytics.summarize_ages(filters)
        print(json.dumps(report, indent=2, default=str))
    finally:
        collection.database.client.close()


if __name__ == '__main__':
    main()

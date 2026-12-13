"""Run on an authorized test database; creates indexes only with explicit consent."""
import argparse
import json
from animal_analytics import AnimalAnalytics, connect_from_env, build_match


def explain(collection, query):
    result = collection.database.command('explain', {'find': collection.name, 'filter': query}, verbosity='executionStats')
    stats = result['executionStats']
    return {key: stats.get(key) for key in ('nReturned', 'executionTimeMillis', 'totalKeysExamined', 'totalDocsExamined')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--breed', required=True)
    parser.add_argument('--create-indexes', action='store_true')
    args = parser.parse_args()
    collection = connect_from_env()
    try:
        query = build_match({'animal_type': 'Dog', 'breed': args.breed})
        result = {'existing_indexes': list(collection.index_information()), 'baseline': explain(collection, query)}
        if args.create_indexes:
            result['indexes'] = AnimalAnalytics(collection).create_indexes()
            result['after'] = explain(collection, query)
        print(json.dumps(result, indent=2))
    finally:
        collection.database.client.close()

if __name__ == '__main__':
    main()

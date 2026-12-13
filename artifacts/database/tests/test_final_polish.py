import unittest
from animal_analytics import AnimalAnalytics, SearchOptions, age_summary_pipeline, summary_pipeline
from test_animal_analytics import FakeCollection

class FinalPolishTests(unittest.TestCase):
    def test_age_summary_matches_validated_filters(self):
        p = age_summary_pipeline({'animal_type': 'Dog'})
        self.assertEqual(p[0]['$match']['animal_type']['$regex'], '^Dog$')
        self.assertEqual(p[1]['$group']['count'], {'$sum': 1})

    def test_age_summary_boundaries_and_unknown(self):
        cond = age_summary_pipeline({})[1]['$group']['_id']['$cond']
        self.assertEqual(cond[0]['$and'][0], {'$isNumber': '$age_upon_outcome_in_weeks'})
        self.assertEqual(cond[0]['$and'][1], {'$gte': ['$age_upon_outcome_in_weeks', 0]})
        self.assertEqual([b['case']['$lt'][1] for b in cond[1]['$switch']['branches']], [26, 52, 260])
        self.assertEqual(cond[2], 'Unknown')

    def test_age_summary_rejects_unsafe_field(self):
        with self.assertRaises(ValueError): age_summary_pipeline({'$where': 'x'})

    def test_age_summary_uses_aggregation(self):
        c = FakeCollection()
        AnimalAnalytics(c).summarize_ages({})
        self.assertEqual(c.pipeline, age_summary_pipeline({}))

    def test_boolean_limits_rejected(self):
        with self.assertRaises(ValueError): summary_pipeline({}, 'breed', True)
        with self.assertRaises(ValueError): AnimalAnalytics(FakeCollection()).search(SearchOptions({}, True))

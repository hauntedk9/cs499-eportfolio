import unittest
from animal_analytics import AnimalAnalytics, SearchOptions, build_match, summary_pipeline

class FakeCursor:
    def __init__(self, records): self.records = records
    def limit(self, n): return self.records[:n]
    def explain(self): return {"queryPlanner": {"winningPlan": {"stage": "COLLSCAN"}}}

class FakeCollection:
    def __init__(self): self.query=None;self.pipeline=None;self.indices=[]
    def find(self, query, projection=None):
        self.query=query
        return FakeCursor([{"animal_type":"Dog","breed":"Retriever"}])
    def aggregate(self, pipeline): self.pipeline=pipeline;return [{"_id":"Retriever","count":3}]
    def create_index(self, spec): self.indices.append(spec);return "index_" + spec[0][0]

class AnalyticsTests(unittest.TestCase):
    def test_build_allowlisted_query(self):
        self.assertEqual(build_match({"breed":"Retriever"}), {"breed":{"$regex":"^Retriever$","$options":"i"}})
    def test_regex_injection_escaped(self): self.assertIn(r"\.\*", build_match({"breed":".*"})["breed"]["$regex"])
    def test_unknown_field_rejected(self):
        with self.assertRaises(ValueError): build_match({"$where":"attack"})
    def test_empty_value_rejected(self):
        with self.assertRaises(ValueError): build_match({"breed":" "})
    def test_invalid_group_rejected(self):
        with self.assertRaises(ValueError): summary_pipeline({},"$function")
    def test_pipeline(self):
        p=summary_pipeline({"animal_type":"Dog"},"breed",5)
        self.assertEqual(p[1]["$group"]["_id"],{"$ifNull":["$breed","Unknown"]})
        self.assertEqual(p[-1],{"$limit":5})
    def test_search_limit(self):
        c=FakeCollection();self.assertEqual(len(AnimalAnalytics(c).search(SearchOptions({},1))),1)
        with self.assertRaises(ValueError): AnimalAnalytics(c).search(SearchOptions({},0))
    def test_summary_and_indices(self):
        c=FakeCollection(); a=AnimalAnalytics(c)
        self.assertEqual(a.summarize({},"breed")[0]["count"],3)
        self.assertEqual(len(a.create_indexes()),3)
        self.assertEqual(len(c.indices),3)
    def test_explain(self): self.assertIn("queryPlanner",AnimalAnalytics(FakeCollection()).explain_search({}))
if __name__ == "__main__": unittest.main()

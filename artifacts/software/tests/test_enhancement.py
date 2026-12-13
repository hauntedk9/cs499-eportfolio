import json
import tempfile
import unittest
from pathlib import Path
from shelter.filters import AnimalFilters, FilterValidationError
from shelter.presets import PresetStore
from shelter.repository import build_query, MemoryAnimalRepository
from shelter.service import AnimalService
from shelter.demo_data import ANIMALS

class FilterTests(unittest.TestCase):
    def test_valid_filters(self):
        c = AnimalFilters.from_values(" Lab ", "Dog", "Neutered Male", "4", "104")
        self.assertEqual((c.breed, c.min_age_weeks, c.max_age_weeks), ("Lab", 4, 104))
    def test_invalid_ages(self):
        for low, high in [(10, 2), (-1, 5), ("abc", 9), (4.5, 8)]:
            with self.subTest(low=low):
                with self.assertRaises(FilterValidationError):
                    AnimalFilters.from_values(min_age_weeks=low, max_age_weeks=high)
    def test_regex_is_escaped(self):
        self.assertEqual(build_query(AnimalFilters.from_values(breed=".*"))["breed"]["$regex"], r"\.\*")
    def test_unexpected_field_rejected(self):
        with self.assertRaises(TypeError):
            AnimalFilters.from_values(secret="bad")

class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = AnimalService(MemoryAnimalRepository(ANIMALS))
    def test_matching(self):
        result = self.service.search(breed="Labrador", animal_type="Dog")
        self.assertEqual(len(result.rows), 2)
    def test_no_results(self):
        result = self.service.search(breed="Unobtainium")
        self.assertEqual(result.rows, [])
        self.assertIn("No matching", result.message)
    def test_invalid_input(self):
        result = self.service.search(min_age_weeks="wrong")
        self.assertTrue(result.error)
    def test_database_failure_does_not_leak_details(self):
        class Broken:
            def search(self, criteria):
                raise RuntimeError("password=super-secret")
        result = AnimalService(Broken()).search()
        self.assertTrue(result.error)
        self.assertNotIn("super-secret", result.message)

class PresetTests(unittest.TestCase):
    def test_save_and_reuse(self):
        with tempfile.TemporaryDirectory() as directory:
            store = PresetStore(Path(directory) / "presets.json")
            store.save("Dogs", AnimalFilters.from_values(animal_type="Dog", min_age_weeks=10))
            loaded = store.get("Dogs")
            self.assertEqual((loaded.animal_type, loaded.min_age_weeks), ("Dog", 10))
    def test_invalid_preset_name(self):
        with tempfile.TemporaryDirectory() as directory:
            store = PresetStore(Path(directory) / "presets.json")
            with self.assertRaises(FilterValidationError):
                store.save("", AnimalFilters())
    def test_malformed_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "presets.json"
            path.write_text("not-json", encoding="utf-8")
            with self.assertRaises(ValueError):
                PresetStore(path).load()

if __name__ == "__main__":
    unittest.main()

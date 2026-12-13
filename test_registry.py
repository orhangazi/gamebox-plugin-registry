import json
import unittest
from validate import ROOT, validate


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "catalog.json").read_bytes())

    def test_catalog(self):
        validate(self.data)

    def test_duplicate(self):
        self.data["plugins"].append(self.data["plugins"][0])
        with self.assertRaises(ValueError):
            validate(self.data)

    def test_bad_release(self):
        epic = next(i for i in self.data["plugins"] if i["id"] == "gamebox.epicgames")
        for field, bad in [("repository", "fake/official"), ("url", "https://example.org/a.zip"),
                           ("version", "latest"), ("sha256", "abc"), ("size", -1)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate({**self.data, "plugins": [
                    {**item, field: bad} if item is epic else item for item in self.data["plugins"]
                ]})

import unittest

from patterns.creational.home import OfficeFactory

from patterns.structural.lighting import (
    LegacyLamp,
    LampAdapter,
    LightingFacade
)


class StructuralTests(unittest.TestCase):

    def setUp(self):
        self.desk = OfficeFactory().create_light(1, 10)

        self.legacy = LegacyLamp()

        self.hall = LampAdapter(
            2,
            "Hall",
            20,
            self.legacy
        )

        self.api = LightingFacade([
            self.desk,
            self.hall
        ])

    # Test 1 - Adapter

    def test_adapter(self):
        self.hall.turn_on()

        self.assertEqual(
            self.legacy.power,
            1
        )

        self.legacy.write_power(0)

        self.assertFalse(
            self.hall.get_status()["is_on"]
        )

    # Test 2 - Decorator

    def test_decorator(self):
        self.api.set_power(True, 10)
        self.api.set_power(False, 10)

        self.assertEqual(
            [s["is_on"] for s in self.api.log],
            [True, False]
        )

        self.assertEqual(
            self.api.log[0]["brightness"],
            90
        )

    # Test 3 - Composite

    def test_composite(self):
        self.api.home.turn_on()

        self.assertTrue(self.desk.is_on)
        self.assertTrue(self.hall.is_on)

        self.api.home.turn_off()

        self.assertFalse(self.desk.is_on)
        self.assertFalse(self.hall.is_on)

    # Test 4 - Facade

    def test_facade(self):
        self.api.set_power(True)
        self.api.set_power(False, 20)

        self.assertTrue(self.desk.is_on)
        self.assertFalse(self.hall.is_on)

    # Test 5 - Invalid requests

    def test_invalid_request(self):
        with self.assertRaises(KeyError):
            self.api.set_power(True, 999)

        with self.assertRaises(ValueError):
            self.api.set_power("false")

        self.assertEqual(self.api.log, [])
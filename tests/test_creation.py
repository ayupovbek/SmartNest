import unittest

from models.device import MotionSensor, TemperatureSensor

from patterns.creational.home import (
    MotionSetup,
    TemperatureSetup,
    HallwayFactory,
    OfficeFactory,
    RuleBuilder
)


class CreationTests(unittest.TestCase):

    # Test 1 - Factory Method

    def test_install(self):
        for setup, cls in [
            (MotionSetup(), MotionSensor),
            (TemperatureSetup(), TemperatureSensor)
        ]:
            sensor = setup.install(1, 7)

            self.assertIsInstance(sensor, cls)
            self.assertTrue(sensor.is_on)
            self.assertEqual(sensor.room_id, 7)

    # Test 2 - Abstract Factory

    def test_room_kits(self):
        for factory, cls, level in [
            (HallwayFactory(), MotionSensor, 25),
            (OfficeFactory(), TemperatureSensor, 90)
        ]:
            light = factory.create_light(1, 7)
            sensor = factory.create_sensor(2, 7)

            self.assertIsInstance(sensor, cls)

            self.assertEqual(
                light.get_status()["brightness"],
                level
            )

            self.assertEqual(
                light.room_id,
                sensor.room_id
            )

    # Test 3 - Builder validation

    def test_missing_action(self):
        with self.assertRaises(ValueError):
            RuleBuilder("Empty").when(lambda: True).build()

    # Test 4 - Automatic lighting scenario

    def test_motion_light(self):
        factory = HallwayFactory()

        light = factory.create_light(1, 7)
        sensor = factory.create_sensor(2, 7)

        rule = (
            RuleBuilder("Hallway motion")
            .when(lambda: sensor.get_status()["reading"] is True)
            .then(light.turn_on)
            .build()
        )

        sensor.update(False)

        self.assertFalse(rule.run())
        self.assertFalse(light.is_on)

        sensor.update(True)

        self.assertTrue(rule.run())
        self.assertTrue(light.is_on)


if __name__ == "__main__":
    unittest.main()
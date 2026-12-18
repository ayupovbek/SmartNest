"""Automated tests for SmartNest devices."""

import json
import unittest

from models.device import (
    Device,
    Sensor,
    SmartLight,
    SmartTV,
    AirConditioner,
    SmartPlug,
    SmartLock,
    MotionSensor,
    SmokeSensor,
    TemperatureSensor,
)


class DeviceTests(unittest.TestCase):

    def test_abstract_classes(self):
        for cls in (Device, Sensor):
            with self.assertRaises(TypeError):
                cls(1, "Test", 1)

    def test_all_devices(self):
        for cls in (
            SmartLight,
            SmartTV,
            AirConditioner,
            SmartPlug,
            SmartLock,
            MotionSensor,
            SmokeSensor,
            TemperatureSensor,
        ):
            with self.subTest(device=cls.__name__):
                obj = cls(1, "Test", 2)

                self.assertFalse(obj.is_on)

                obj.turn_on()

                status = obj.get_status()

                self.assertTrue(status["is_on"])
                self.assertEqual(status["type"], cls.__name__)
                self.assertEqual(status["room_id"], 2)

                json.dumps(status, allow_nan=False)

                obj.turn_off()

                self.assertFalse(obj.is_on)

    def test_settings(self):
        for cls, key, low, high in (
            (SmartLight, "brightness", 0, 100),
            (SmartTV, "volume", 0, 100),
            (AirConditioner, "temperature", 16, 30),
            (SmartPlug, "power_limit", 1, 3680),
        ):
            with self.subTest(key=key):
                obj = cls(1, "Test", 1, low)

                self.assertEqual(obj.get_status()[key], low)

                setter = getattr(obj, "set_" + key)
                setter(high)

                for bad in (low - 1, high + 1, True, "5", None):
                    with self.assertRaises(ValueError):
                        setter(bad)

                self.assertEqual(obj.get_status()[key], high)

    def test_independent_lights(self):
        a = SmartLight(1, "Desk", 1, 65)
        b = SmartLight(2, "Ceiling", 1)

        a.turn_on()

        self.assertFalse(b.is_on)

        a.turn_off()

        self.assertEqual(a.get_status()["brightness"], 65)

    def test_lock(self):
        door = SmartLock(1, "Door", 1)

        with self.assertRaises(RuntimeError):
            door.unlock()

        door.turn_on()
        door.unlock()

        self.assertFalse(door.get_status()["locked"])

        door.lock()
        door.turn_off()

        self.assertTrue(door.get_status()["locked"])

    def test_binary_sensors(self):
        for cls in (MotionSensor, SmokeSensor):
            sensor = cls(1, "Sensor", 1)

            with self.assertRaises(RuntimeError):
                sensor.update(True)

            sensor.turn_on()
            sensor.update(False)

            self.assertIs(sensor.get_status()["reading"], False)

            sensor.update(True)

            self.assertIs(sensor.get_status()["reading"], True)

            with self.assertRaises(ValueError):
                sensor.update("False")

            sensor.turn_off()

            self.assertIsNone(sensor.get_status()["reading"])

    def test_temperature(self):
        sensor = TemperatureSensor(1, "Room", 1)

        sensor.turn_on()
        sensor.update(23.5)

        for bad in (True, "24", float("nan"), float("inf"), -51, 101):
            with self.assertRaises(ValueError):
                sensor.update(bad)

        self.assertEqual(sensor.get_status()["reading"], 23.5)


if __name__ == "__main__":
    unittest.main()
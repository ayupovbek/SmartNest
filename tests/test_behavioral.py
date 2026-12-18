import unittest

from models.device import SmartLight, AirConditioner

from patterns.structural.lighting import LightingFacade

from patterns.creational.home import RuleBuilder

from patterns.behavioral.control import (
    ObservableMotionSensor,
    ClimateController,
    eco,
    LightCommand,
    SecuritySystem,
    Disarmed,
    Armed,
    Alarm,
    run_command
)


class BehavioralTests(unittest.TestCase):

    # Test 1 - Observer

    def test_observer(self):
        sensor = ObservableMotionSensor(
            1,
            "Motion",
            1
        )

        sensor.turn_on()

        lamp = SmartLight(
            2,
            "Desk",
            1
        )

        rule = (
            RuleBuilder("Auto light")
            .when(
                lambda: sensor.get_status()["reading"] is True
            )
            .then(lamp.turn_on)
            .build()
        )

        events = []

        sensor.subscribe(events.append)

        sensor.subscribe(
            lambda value: rule.run()
        )

        sensor.update(False)

        self.assertFalse(lamp.is_on)

        sensor.update(True)

        self.assertTrue(lamp.is_on)

        self.assertEqual(
            events,
            [False, True]
        )

    # Test 2 - Strategy

    def test_strategy(self):
        control = ClimateController(
            AirConditioner(1, "AC", 1)
        )

        self.assertTrue(
            control.adjust(25)
        )

        control.strategy = eco

        self.assertFalse(
            control.adjust(25)
        )

        self.assertTrue(
            control.adjust(28)
        )

    # Test 3 - Command

    def test_undo(self):
        a = SmartLight(1, "Desk", 1)
        b = SmartLight(2, "Hall", 2)

        a.turn_on()

        api = LightingFacade([a, b])

        cmd = LightCommand(
            api.home,
            False
        )

        run_command(
            cmd,
            authorized=True,
            online=True
        )

        self.assertFalse(a.is_on)
        self.assertFalse(b.is_on)

        cmd.undo()

        self.assertTrue(a.is_on)
        self.assertFalse(b.is_on)

        with self.assertRaises(RuntimeError):
            cmd.undo()

    # Test 4 - State

    def test_security(self):
        sensor = ObservableMotionSensor(
            1,
            "Motion",
            1
        )

        sensor.turn_on()

        system = SecuritySystem()

        sensor.subscribe(system.on_motion)

        sensor.update(True)

        self.assertIsInstance(
            system.state,
            Disarmed
        )

        system.arm()

        sensor.update(False)

        self.assertIsInstance(
            system.state,
            Armed
        )

        sensor.update(True)

        self.assertIsInstance(
            system.state,
            Alarm
        )

        system.disarm()

        self.assertIsInstance(
            system.state,
            Disarmed
        )

    # Test 5 - Chain of Responsibility

    def test_checks(self):
        lamp = SmartLight(
            1,
            "Desk",
            1
        )

        cmd = LightCommand(
            lamp,
            True
        )

        with self.assertRaisesRegex(
            PermissionError,
            "Access denied"
        ):
            run_command(
                cmd,
                authorized=False,
                online=False
            )

        with self.assertRaisesRegex(
            PermissionError,
            "Device offline"
        ):
            run_command(
                cmd,
                authorized=True,
                online=False
            )

        self.assertFalse(lamp.is_on)

        run_command(
            cmd,
            authorized=True,
            online=True
        )

        self.assertTrue(lamp.is_on)
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable

from models.device import SmartLight, MotionSensor, TemperatureSensor


# ============================================================
# PATTERN 1 - FACTORY METHOD
# ============================================================

class SensorSetup(ABC):

    @abstractmethod
    def create_sensor(self, device_id, room_id):
        pass

    def install(self, device_id, room_id):
        sensor = self.create_sensor(device_id, room_id)
        sensor.turn_on()
        return sensor


class MotionSetup(SensorSetup):

    def create_sensor(self, device_id, room_id):
        return MotionSensor(
            device_id,
            "Motion",
            room_id
        )


class TemperatureSetup(SensorSetup):

    def create_sensor(self, device_id, room_id):
        return TemperatureSensor(
            device_id,
            "Temperature",
            room_id
        )


# ============================================================
# PATTERN 2 - ABSTRACT FACTORY
# ============================================================

class RoomFactory(ABC):

    @abstractmethod
    def create_light(self, device_id, room_id):
        pass

    @abstractmethod
    def create_sensor(self, device_id, room_id):
        pass


class HallwayFactory(RoomFactory):

    def create_light(self, device_id, room_id):
        return SmartLight(
            device_id,
            "Night light",
            room_id,
            25
        )

    def create_sensor(self, device_id, room_id):
        return MotionSetup().install(device_id, room_id)


class OfficeFactory(RoomFactory):

    def create_light(self, device_id, room_id):
        return SmartLight(
            device_id,
            "Desk light",
            room_id,
            90
        )

    def create_sensor(self, device_id, room_id):
        return TemperatureSetup().install(device_id, room_id)


# ============================================================
# PATTERN 3 - BUILDER
# ============================================================

@dataclass(frozen=True)
class Rule:
    name: str
    condition: Callable[[], bool]
    actions: tuple[Callable[[], None], ...]

    def run(self):
        if not self.condition():
            return False

        for action in self.actions:
            action()

        return True


class RuleBuilder:

    def __init__(self, name):
        self.name = name.strip()
        self.condition = None
        self.actions = []

    def when(self, condition):
        if not callable(condition):
            raise TypeError("Expected a condition function")

        self.condition = condition
        return self

    def then(self, action):
        if not callable(action):
            raise TypeError("Expected an action function")

        self.actions.append(action)
        return self

    def build(self):
        if not self.name or self.condition is None or not self.actions:
            raise ValueError(
                "A rule needs a name, a condition and an action"
            )

        return Rule(
            self.name,
            self.condition,
            tuple(self.actions)
        )
"""SmartNest device models. All readings and actions are simulated."""

from abc import ABC, abstractmethod


def _integer(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"Expected an integer from {minimum} to {maximum}")
    return value


def _boolean(value):
    if type(value) is not bool:
        raise ValueError("Expected True or False")
    return value


class Device(ABC):
    def __init__(self, device_id, name, room_id):
        self.device_id = device_id
        self.name = name
        self.room_id = room_id
        self._is_on = False

    @property
    def is_on(self):
        return self._is_on

    def turn_on(self):
        self._is_on = True

    def turn_off(self):
        self._is_on = False

    @abstractmethod
    def get_status(self):
        return {
            "device_id": self.device_id,
            "name": self.name,
            "room_id": self.room_id,
            "type": type(self).__name__,
            "is_on": self.is_on,
        }


class SmartLight(Device):
    def __init__(self, device_id, name, room_id, brightness=100):
        super().__init__(device_id, name, room_id)
        self.set_brightness(brightness)

    def set_brightness(self, value):
        self._brightness = _integer(value, 0, 100)

    def get_status(self):
        return {
            **super().get_status(),
            "brightness": self._brightness
        }


class AirConditioner(Device):
    def __init__(self, device_id, name, room_id, temperature=22):
        super().__init__(device_id, name, room_id)
        self.set_temperature(temperature)

    def set_temperature(self, value):
        self._temperature = _integer(value, 16, 30)

    def get_status(self):
        return {
            **super().get_status(),
            "temperature": self._temperature
        }


class SmartTV(Device):
    def __init__(self, device_id, name, room_id, volume=20):
        super().__init__(device_id, name, room_id)
        self.set_volume(volume)

    def set_volume(self, value):
        self._volume = _integer(value, 0, 100)

    def get_status(self):
        return {
            **super().get_status(),
            "volume": self._volume
        }


class SmartPlug(Device):
    def __init__(self, device_id, name, room_id, power_limit=2000):
        super().__init__(device_id, name, room_id)
        self.set_power_limit(power_limit)

    def set_power_limit(self, watts):
        self._power_limit = _integer(watts, 1, 3680)

    def get_status(self):
        return {
            **super().get_status(),
            "power_limit": self._power_limit
        }


class SmartLock(Device):
    def __init__(self, device_id, name, room_id):
        super().__init__(device_id, name, room_id)
        self._locked = True

    def lock(self):
        self._locked = True

    def unlock(self):
        if not self.is_on:
            raise RuntimeError("Lock controller is off")
        self._locked = False

    def get_status(self):
        return {
            **super().get_status(),
            "locked": self._locked
        }


class Sensor(Device):
    def __init__(self, device_id, name, room_id):
        super().__init__(device_id, name, room_id)
        self._reading = None

    def update(self, value):
        if not self.is_on:
            raise RuntimeError("Sensor is off")
        self._reading = self._validate(value)

    @abstractmethod
    def _validate(self, value):
        pass

    def turn_off(self):
        super().turn_off()
        self._reading = None

    def get_status(self):
        return {
            **super().get_status(),
            "reading": self._reading
        }


class MotionSensor(Sensor):
    def _validate(self, value):
        return _boolean(value)


class SmokeSensor(Sensor):
    def _validate(self, value):
        return _boolean(value)


class TemperatureSensor(Sensor):
    def _validate(self, value):
        if type(value) not in (int, float) or not -50 <= value <= 100:
            raise ValueError("Expected a temperature from -50 to 100 C")
        return float(value)
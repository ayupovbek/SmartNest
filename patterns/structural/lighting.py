from models.device import Device


# ============================================================
# EXTERNAL DEVICE SIMULATION
# ============================================================

class LegacyLamp:
    def __init__(self):
        self.power = 0

    def write_power(self, value):
        self.power = value


# ============================================================
# PATTERN 4 - ADAPTER
# ============================================================

class LampAdapter(Device):

    def __init__(self, device_id, name, room_id, lamp):
        super().__init__(device_id, name, room_id)
        self.lamp = lamp

    @property
    def is_on(self):
        return self.lamp.power == 1

    def turn_on(self):
        self.lamp.write_power(1)

    def turn_off(self):
        self.lamp.write_power(0)

    def get_status(self):
        return super().get_status()


# ============================================================
# PATTERN 5 - DECORATOR
# ============================================================

class LoggedLight:

    def __init__(self, light, log):
        self.light = light
        self.log = log

    def _record(self):
        self.log.append(self.light.get_status())

    def turn_on(self):
        self.light.turn_on()
        self._record()

    def turn_off(self):
        self.light.turn_off()
        self._record()

    def get_status(self):
        return self.light.get_status()


# ============================================================
# PATTERN 6 - COMPOSITE
# ============================================================

class LightGroup:

    def __init__(self, name, children):
        self.name = name
        self.children = tuple(children)

    def turn_on(self):
        for child in self.children:
            child.turn_on()

    def turn_off(self):
        for child in self.children:
            child.turn_off()

    def get_status(self):
        return {
            "name": self.name,
            "children": [
                child.get_status()
                for child in self.children
            ],
        }


# ============================================================
# PATTERN 7 - FACADE
# ============================================================

class LightingFacade:

    def __init__(self, lights):
        self.log = []
        rooms = {}

        for light in lights:
            rooms.setdefault(light.room_id, []).append(
                LoggedLight(light, self.log)
            )

        self.rooms = {
            key: LightGroup(f"Room {key}", items)
            for key, items in rooms.items()
        }

        self.home = LightGroup(
            "Home",
            self.rooms.values()
        )

    def set_power(self, enabled, room_id=None):
        if type(enabled) is not bool:
            raise ValueError("Expected True or False")

        target = (
            self.home
            if room_id is None
            else self.rooms[room_id]
        )

        if enabled:
            target.turn_on()
        else:
            target.turn_off()

        return target.get_status()
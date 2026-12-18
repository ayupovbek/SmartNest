from models.device import MotionSensor
from patterns.structural.lighting import LightGroup


# ============================================================
# PATTERN 8 - OBSERVER
# ============================================================

class ObservableMotionSensor(MotionSensor):

    def __init__(self, device_id, name, room_id):
        super().__init__(device_id, name, room_id)
        self.listeners = []

    def subscribe(self, callback):
        if callback not in self.listeners:
            self.listeners.append(callback)

    def unsubscribe(self, callback):
        self.listeners.remove(callback)

    def update(self, value):
        super().update(value)

        for callback in tuple(self.listeners):
            callback(value)


# ============================================================
# PATTERN 9 - STRATEGY
# ============================================================

def comfort(temperature):
    return temperature > 23


def eco(temperature):
    return temperature > 27


class ClimateController:

    def __init__(self, ac, strategy=comfort):
        self.ac = ac
        self.strategy = strategy

    def adjust(self, temperature):
        if self.strategy(temperature):
            self.ac.turn_on()
        else:
            self.ac.turn_off()

        return self.ac.is_on


# ============================================================
# PATTERN 10 - COMMAND
# ============================================================

def leaves(target):
    if isinstance(target, LightGroup):
        for child in target.children:
            yield from leaves(child)
    else:
        yield target


class LightCommand:

    def __init__(self, target, enabled):
        if type(enabled) is not bool:
            raise ValueError("Expected True or False")

        self.target = target
        self.enabled = enabled
        self.previous = None

    def execute(self):
        if self.previous is not None:
            raise RuntimeError("Already executed")

        self.previous = [
            (lamp, lamp.get_status()["is_on"])
            for lamp in leaves(self.target)
        ]

        if self.enabled:
            self.target.turn_on()
        else:
            self.target.turn_off()

    def undo(self):
        if self.previous is None:
            raise RuntimeError("Nothing to undo")

        for lamp, was_on in self.previous:
            if was_on:
                lamp.turn_on()
            else:
                lamp.turn_off()

        self.previous = None


# ============================================================
# PATTERN 11 - STATE
# ============================================================

class Disarmed:

    def motion(self, system):
        pass


class Armed:

    def motion(self, system):
        system.state = Alarm()


class Alarm:

    def motion(self, system):
        pass


class SecuritySystem:

    def __init__(self):
        self.state = Disarmed()

    def arm(self):
        if isinstance(self.state, Disarmed):
            self.state = Armed()

    def disarm(self):
        self.state = Disarmed()

    def on_motion(self, detected):
        if detected:
            self.state.motion(self)


# ============================================================
# PATTERN 12 - CHAIN OF RESPONSIBILITY
# ============================================================

class Check:

    def __init__(self, condition, error, next_check=None):
        self.condition = condition
        self.error = error
        self.next_check = next_check

    def handle(self, request):
        if not self.condition(request):
            raise PermissionError(self.error)

        if self.next_check:
            self.next_check.handle(request)


checks = Check(
    lambda r: r.get("authorized") is True,
    "Access denied",

    Check(
        lambda r: r.get("online") is True,
        "Device offline"
    )
)


def run_command(command, *, authorized, online):
    checks.handle({
        "authorized": authorized,
        "online": online
    })

    command.execute()
"""Request-scoped simulation. SQLite commits the whole action or none of it."""
from models.device import AirConditioner, SmartLight, SmartTV, SmartPlug, SmartLock, SmokeSensor
from patterns.creational.home import OfficeFactory, HallwayFactory, RuleBuilder
from patterns.structural.lighting import LegacyLamp, LampAdapter, LightingFacade, LoggedLight
from patterns.behavioral.control import (
    ObservableMotionSensor, SecuritySystem, Armed, Alarm, Disarmed,
    ClimateController, comfort, eco, LightCommand, run_command
)

ROOMS = {1: 'Office', 2: 'Hallway'}
KITS = {1: OfficeFactory(), 2: HallwayFactory()}
DEFAULT = dict(mode='Comfort', temp=25, security='Disarmed', auto=True,
               locked=True, tv=False, volume=30, plug=False, smoke=False,
               schedule='', clock='18:00', undo={}, tariff=30, offline=False)


class Home:
    def __init__(self, db, state, authorized):
        self.db, self.s, self.authorized = db, state, authorized
        self.rows = [dict(row) for row in db.execute('SELECT * FROM lights ORDER BY id')]
        self.lights = {}
        for row in self.rows:
            key, name, room = row['id'], row['name'], row['room_id']
            lamp = (LampAdapter(key, name, room, LegacyLamp()) if key == 3
                    else SmartLight(key, name, room, row['brightness']))
            if row['is_on']:
                lamp.turn_on()
            self.lights[key] = lamp
        self.api = LightingFacade(self.lights.values())
        self.guard = SecuritySystem()
        self.guard.state = {'Armed': Armed, 'Alarm': Alarm, 'Disarmed': Disarmed}[state['security']]()
        self.ac = AirConditioner(101, 'Office AC', 1)
        self.temperature = KITS[1].create_sensor(102, 1)
        source = KITS[2].create_sensor(103, 2)
        self.motion = ObservableMotionSensor(source.device_id, source.name, source.room_id)
        self.motion.turn_on()
        self.motion.subscribe(self.guard.on_motion)
        rule = (RuleBuilder('Light the hallway')
                .when(lambda: self.s['auto'] and not self.s['offline'] and self.motion.get_status()['reading'])
                .then(lambda: self.power('room', 2, True)).build())
        self.motion.subscribe(lambda detected: rule.run())
        self.tv = SmartTV(104, 'Office TV', 1, state['volume'])
        self.plug = SmartPlug(105, 'Office plug', 1)
        self.lock = SmartLock(106, 'Front door', 2)
        self.smoke = SmokeSensor(107, 'Smoke sensor', 2)
        self.lock.turn_on()
        self.smoke.turn_on()
        if not state['locked']:
            self.lock.unlock()
        if state['tv']:
            self.tv.turn_on()
        if state['plug']:
            self.plug.turn_on()
        self.refresh()

    def refresh(self):
        self.temperature.update(self.s['temp'])
        strategy = eco if self.s['mode'] == 'Eco' else comfort
        self.s['ac'] = ClimateController(self.ac, strategy).adjust(
            self.temperature.get_status()['reading'])
        self.s['security'] = type(self.guard.state).__name__
        self.smoke.update(self.s['smoke'])

    def log(self, text):
        self.db.execute('INSERT INTO history(action) VALUES (?)', (text,))

    def power(self, scope, key, enabled):
        target = self.api.home
        if scope == 'room':
            target = self.api.rooms[key]
        elif scope == 'lamp' and key:
            target = LoggedLight(self.lights[key], self.api.log)
        cmd = LightCommand(target, enabled)
        run_command(cmd, authorized=self.authorized, online=not self.s['offline'])
        self.s['undo'] = {str(lamp.get_status()['device_id']): old
                          for lamp, old in cmd.previous}
        self.save_lights()

    def save_lights(self):
        for event in self.api.log:
            self.db.execute('UPDATE lights SET is_on=? WHERE id=?',
                            (event['is_on'], event['device_id']))
            self.log(event['name'] + (' - ON' if event['is_on'] else ' - OFF'))
        self.api.log.clear()

    def undo(self):
        if self.s['offline']:
            raise PermissionError('Device offline')
        if not self.s['undo']:
            raise ValueError('No command to undo')
        cmd = LightCommand(self.api.home, False)
        cmd.previous = [(LoggedLight(self.lights[int(k)], self.api.log), old)
                        for k, old in self.s['undo'].items()]
        cmd.undo()
        self.save_lights()
        self.s['undo'] = {}
        self.log('Undo · restored previous lights')

    def apply(self, action, data):
        s = self.s

        def number(field, low, high):
            value = int(data[field])
            if not low <= value <= high:
                raise ValueError('Value outside allowed range')
            return value

        if action == 'room':
            self.power('room', number('room', 1, 2), bool(number('value', 0, 1)))
        elif action == 'undo':
            self.undo()
        elif action == 'add':
            room = number('room', 1, 2)
            name = data['name'].strip()
            if not 1 <= len(name) <= 36:
                raise ValueError('Enter a short device name')
            factory = KITS[room]
            light = factory.create_light(0, room)
            self.db.execute('INSERT INTO lights(name,room_id,brightness,is_on) VALUES (?,?,?,0)',
                            (name, room, light.get_status()['brightness']))
            self.log(f'{name} added · {ROOMS[room]} preset')
        elif action == 'brightness':
            key = int(data['id'])
            lamp = self.lights[key]
            if not isinstance(lamp, SmartLight):
                raise ValueError('Legacy lamp supports power only')
            level = number('level', 1, 100)
            lamp.set_brightness(level)
            self.db.execute('UPDATE lights SET brightness=? WHERE id=?', (level, key))
            self.log(f'{lamp.name} · {level}%')
        elif action == 'climate':
            if data['mode'] not in ('Eco', 'Comfort'):
                raise ValueError('Unknown strategy')
            s.update(temp=number('temp', 10, 40), mode=data['mode'])
            self.refresh()
            self.log(f"{s['mode']} · {s['temp']} °C · AC {'on' if s['ac'] else 'off'}")
        elif action in ('tv', 'plug'):
            device = self.tv if action == 'tv' else self.plug
            (device.turn_off if device.is_on else device.turn_on)()
            s[action] = device.is_on
            self.log(device.name + (' - ON' if device.is_on else ' - OFF'))
        elif action == 'volume':
            self.tv.set_volume(number('volume', 0, 100))
            s['volume'] = self.tv.get_status()['volume']
            self.log(f"TV volume · {s['volume']}%")
        elif action == 'lock':
            (self.lock.unlock if s['locked'] else self.lock.lock)()
            s['locked'] = self.lock.get_status()['locked']
            self.log('Door locked' if s['locked'] else 'Door unlocked')
        elif action in ('arm', 'disarm', 'motion'):
            if action == 'motion':
                self.motion.update(True)
            elif action == 'arm':
                self.guard.arm()
            else:
                self.guard.disarm()
            self.refresh()
            self.log(f"{action.title()} · {s['security']}")
        elif action in ('auto', 'offline', 'smoke'):
            s[action] = not s[action]
            self.refresh()
            self.log({'auto':'Motion lighting', 'offline':'Lighting offline simulation',
                      'smoke':'Smoke alert'}[action] + (' · ON' if s[action] else ' · OFF'))
        elif action == 'tariff':
            s['tariff'] = number('tariff', 1, 1000)
            self.log(f"Demo tariff · {s['tariff']} KZT/kWh")
        elif action in ('schedule', 'clock'):
            from datetime import time
            value = data['time']
            if value or action == 'clock':
                value = time.fromisoformat(value).strftime('%H:%M')
            if action == 'clock' and s['schedule']:
                start, end, due = s['clock'], value, s['schedule']
                if (start < due <= end if start <= end else due > start or due <= end):
                    self.power('home', 0, False)
                    self.log(f'Scheduled lights off · {due}')
            s[action] = value
            self.log(f"{action.title()} · {value or 'disabled'}")
        else:
            raise ValueError('Unknown action')

    def usage(self):
        return {'Lighting': round(sum(9*r['brightness']/100 for r in self.rows if r['is_on']), 1),
                'Cooling': 800 * self.s['ac'], 'Television': 90 * self.s['tv'],
                'Plug load': 45 * self.s['plug']}

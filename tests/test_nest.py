import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from database.db import init_db
from app import create_app


class NestTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'test.db'
        init_db(self.path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE lights SET is_on=0 WHERE id=1")
            db.execute("INSERT INTO history(action) VALUES ('Old event')")
        self.restart()

    def restart(self):
        self.client = create_app(self.path).test_client()
        self.client.post('/login', data=dict(user='demo', password='smartnest'))

    def act(self, action, **fields):
        return self.client.post('/action/' + action, data=fields, follow_redirects=True).text

    def page(self, name='Overview'):
        return self.client.get('/?page=' + name).text

    def test_upgrade_and_undo(self):
        self.assertIn('Old event', self.page())
        self.assertIn('1 of 3 lights on', self.page())
        self.client.post('/power/0/0')
        self.restart()
        page = self.act('undo')
        self.assertIn('1 of 3 lights on', page)
        self.assertIn('/power/3/0', page)

    def test_rooms(self):
        self.act('add', name='Night light', room=2)
        self.assertIn('2 of 4 lights on', self.act('room', room=2, value=1))
        self.assertIn('65%', self.act('brightness', id=1, level=65))

    def test_motion(self):
        self.client.post('/power/0/0')
        self.act('arm')
        page = self.act('motion')
        self.assertIn('1 of 3 lights on', page)
        self.assertIn('Alarm', page)
        self.act('disarm')
        self.act('auto')
        self.client.post('/power/0/0')
        self.assertIn('0 of 3 lights on', self.act('motion'))

    def test_schedule(self):
        self.act('schedule', time='23:00')
        self.assertIn('0 of 3 lights on', self.act('clock', time='00:05'))
        self.assertIn('Scheduled lights off', self.page('Activity'))

    def test_offline(self):
        self.act('offline')
        self.client.post('/power/0/1')
        self.assertIn('1 of 3 lights on', self.page())
        self.act('arm')
        self.assertIn('Alarm', self.act('motion'))

    def test_appliances(self):
        self.act('climate', mode='Eco', temp=25)
        self.assertIn('AC idle', self.page('Automation'))
        self.act('tv')
        self.act('plug')
        self.assertIn('137.2 W', self.page('Energy'))
        self.assertIn('Unlocked', self.act('lock', page='Security'))
        self.assertIn('Smoke detected', self.act('smoke'))

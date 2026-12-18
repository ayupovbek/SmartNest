import json
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, flash, url_for

from database.db import init_db
from .home import Home, DEFAULT, ROOMS

PAGES = ['Overview', 'Rooms', 'Devices', 'Automation', 'Security',
         'Energy', 'Activity', 'Patterns', 'Settings']


def create_app(path=None):
    app = Flask(__name__, static_url_path='/assets')
    app.secret_key = secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_SAMESITE='Strict', MAX_CONTENT_LENGTH=16384)
    path = path or Path(app.root_path).parent / 'database' / 'smartnest.db'
    init_db(path)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS nest_state(id INTEGER PRIMARY KEY, data TEXT)')
        db.execute("INSERT OR IGNORE INTO nest_state VALUES (1, '{}')")

    @app.before_request
    def protect():
        if request.method == 'POST' and request.headers.get('Sec-Fetch-Site') == 'cross-site':
            abort(403)

    def load(db):
        db.row_factory = sqlite3.Row
        values = json.loads(db.execute('SELECT data FROM nest_state WHERE id=1').fetchone()[0])
        return Home(db, DEFAULT | values, session.get('demo') is True)

    @app.get('/')
    def index():
        if not session.get('demo'):
            return render_template('nest.html', logged=False)
        page = request.args.get('page', 'Overview')
        if page not in PAGES:
            abort(404)
        with closing(sqlite3.connect(path)) as db:
            db.execute('BEGIN')
            home = load(db)
            usage = home.usage()
            events = db.execute('SELECT * FROM history ORDER BY id DESC LIMIT ?',
                                (100 if page == 'Activity' else 5,)).fetchall()
            return render_template('nest.html', logged=True, pages=PAGES, page=page,
                                   rooms=ROOMS, lights=home.rows, s=home.s, events=events,
                                   usage=usage, watts=round(sum(usage.values()), 1))

    @app.post('/login')
    def login():
        if (request.form.get('user'), request.form.get('password')) != ('demo', 'smartnest'):
            return render_template('nest.html', logged=False, invalid=True), 401
        session.clear()
        session['demo'] = True
        return redirect('/')

    @app.post('/logout')
    def logout():
        session.clear()
        return redirect('/')

    @app.post('/power/<int:target>/<int:value>')
    @app.post('/action/<action>')
    def change(action=None, target=None, value=None):
        if not session.get('demo'):
            abort(401)
        page = request.form.get('page', 'Overview')
        try:
            with closing(sqlite3.connect(path)) as db, db:
                db.execute('BEGIN IMMEDIATE')
                home = load(db)
                if action is None:
                    if value not in (0, 1):
                        abort(400)
                    home.power('lamp', target, bool(value))
                else:
                    home.apply(action, request.form)
                db.execute('UPDATE nest_state SET data=? WHERE id=1', (json.dumps(home.s),))
        except PermissionError:
            flash('Lighting is offline. Reconnect it in Settings.')
        except KeyError:
            abort(404)
        except (ValueError, OverflowError):
            flash('Check the submitted values and try again.')
        return redirect(url_for('index', page=page if page in PAGES else 'Overview'))

    return app

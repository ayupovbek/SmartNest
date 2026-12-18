import secrets
import sqlite3

from contextlib import closing
from pathlib import Path

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    session
)

from database.db import init_db

from models.device import SmartLight

from patterns.structural.lighting import LightingFacade

from patterns.behavioral.control import (
    LightCommand,
    run_command
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

def create_app(path=None):

    app = Flask(__name__)

    app.secret_key = secrets.token_hex(32)

    path = (
        path
        or Path(app.root_path) / "database" / "smartnest.db"
    )

    init_db(path)


    # ========================================================
    # DASHBOARD
    # ========================================================

    @app.get("/")
    def index():

        if not session.get("demo"):
            return render_template(
                "dashboard.html",
                logged=False
            )

        with closing(sqlite3.connect(path)) as db:

            db.row_factory = sqlite3.Row

            lights = db.execute(
                "SELECT * FROM lights ORDER BY id"
            ).fetchall()

            events = db.execute(
                "SELECT * FROM history ORDER BY id DESC LIMIT 5"
            ).fetchall()

        return render_template(
            "dashboard.html",
            logged=True,
            lights=lights,
            events=events
        )


    # ========================================================
    # DEMO AUTHENTICATION
    # ========================================================

    @app.post("/login")
    def login():

        if (
            request.form.get("user"),
            request.form.get("password")
        ) != ("demo", "smartnest"):

            return "Invalid demo credentials", 401

        session["demo"] = True

        return redirect("/")


    # ========================================================
    # LOGOUT
    # ========================================================

    @app.post("/logout")
    def logout():

        session.clear()

        return redirect("/")


    # ========================================================
    # DEVICE POWER CONTROL
    # ========================================================

    @app.post("/power/<int:target>/<int:value>")
    def power(target, value):

        if not session.get("demo"):
            abort(401)

        if value not in (0, 1):
            abort(400)

        with closing(sqlite3.connect(path)) as db, db:

            db.execute("BEGIN IMMEDIATE")

            lamps = {}

            for key, name, room, level, on in db.execute(
                "SELECT id, name, room_id, brightness, is_on "
                "FROM lights"
            ):

                lamp = SmartLight(
                    key,
                    name,
                    room,
                    level
                )

                if on:
                    lamp.turn_on()

                lamps[key] = lamp

            if target and target not in lamps:
                abort(404)

            selected = (
                [lamps[target]]
                if target
                else lamps.values()
            )

            # Facade, Composite and Decorator

            api = LightingFacade(selected)

            # Command Pattern

            cmd = LightCommand(
                api.home,
                bool(value)
            )

            # Chain of Responsibility

            run_command(
                cmd,
                authorized=session["demo"],
                online=True
            )

            # Save device states and activity history

            for event in api.log:

                db.execute(
                    "UPDATE lights SET is_on=? WHERE id=?",
                    (
                        event["is_on"],
                        event["device_id"]
                    )
                )

                state = (
                    "ON"
                    if event["is_on"]
                    else "OFF"
                )

                db.execute(
                    "INSERT INTO history(action) VALUES (?)",
                    (f"{event['name']} - {state}",)
                )

        return redirect("/")

    return app


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    create_app().run()
"""Runtime check for the holiday lights blueprint.

Puts Home Assistant at a longitude where the real sunset is ~8 s away, with
the off time ~25 s away, so the actual sun and time triggers fire. Covers:
on at sunset, off when sleep mode turns on, back on when it turns off in the
evening, the season toggle, off at the off time, sleep mode clearing outside
the evening leaves a hand-switched tree alone, and the restart check (on
inside the evening, also with an off time after midnight, off
outside it, off when asleep).

    pip install homeassistant
    python tests/holiday_lights_test.py        # ~35 s, exits 1 on any FAIL
"""
import asyncio, logging, shutil, sys, tempfile
from datetime import timedelta
from pathlib import Path
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.setup import async_setup_component
from homeassistant.helpers.sun import get_astral_event_next
import homeassistant.util.dt as dt_util

logging.basicConfig(level=logging.CRITICAL)
REPO = Path(__file__).resolve().parent.parent
CFG = tempfile.mkdtemp(prefix="holiday-bp-test-")
shutil.copytree(REPO / "blueprints" / "automation", Path(CFG) / "blueprints" / "automation" / "ChuckBuilds")
TREE, PORCH, CANDLE = "switch.tree", "switch.porch", "light.candles"
SLEEP, SEASON = "input_boolean.sleepmode", "input_boolean.holiday_season"
calls = []


def place_sunset(hass, seconds):
    """Move the house east/west until the next sunset is `seconds` away (4 min per degree)."""
    target = dt_util.utcnow() + timedelta(seconds=seconds)
    hass.config.latitude, hass.config.longitude = 40.0, 0.0
    for _ in range(12):
        # Search from 12 h before the target, so this is always the sunset nearest to it.
        # (Aiming with tomorrow's sunset can miss: it moves by up to about a minute a day.)
        nearest = get_astral_event_next(hass, "sunset", target - timedelta(hours=12))
        diff = (nearest - target).total_seconds()
        if abs(diff) < 0.5:
            return
        hass.config.longitude = ((hass.config.longitude + diff / 240 + 180) % 360) - 180
    raise SystemExit("could not place sunset")


async def main():
    hass = core.HomeAssistant(CFG)
    loader.async_setup(hass)
    hass.config.skip_pip = True
    hass.config.time_zone = "UTC"
    dt_util.set_default_time_zone(dt_util.UTC)
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)

    now = dt_util.now()
    if now.hour == 23 and now.minute >= 58:
        raise SystemExit("too close to midnight UTC for the evening window; rerun in two minutes")
    place_sunset(hass, 8)
    off_at = (now + timedelta(seconds=25)).strftime("%H:%M:%S")
    later = (now + timedelta(hours=2)).strftime("%H:%M:%S") if now.hour < 21 else "23:59:59"

    def rec(name):
        async def handler(call):
            ids = call.data["entity_id"]
            ids = [ids] if isinstance(ids, str) else ids
            calls.append((name, sorted(ids)))
            for e in ids:
                hass.states.async_set(e, "on" if name.endswith("turn_on") else "off")
        return handler

    for svc in ["homeassistant.turn_on", "homeassistant.turn_off"]:
        d, s = svc.split(".")
        hass.services.async_register(d, s, rec(svc), )

    for e in (TREE, PORCH, CANDLE):
        hass.states.async_set(e, "off")
    hass.states.async_set(TREE, "on")  # left on overnight: the restart check should catch it
    hass.states.async_set("switch.asleep_plug", "on")
    hass.states.async_set("switch.late", "off")
    hass.states.async_set(SLEEP, "off")
    hass.states.async_set(SEASON, "on")
    hass.states.async_set("input_boolean.asleep", "on")

    assert await async_setup_component(hass, "sun", {"sun": {}})
    bp = lambda i: {"path": "ChuckBuilds/holiday_lights.yaml", "input": i}
    assert await async_setup_component(hass, "automation", {"automation": [
        {"id": "tree", "alias": "tree", "use_blueprint": bp({
            "lights": [TREE], "off_time": off_at, "sleep_toggle": SLEEP, "season_toggle": SEASON})},
        # Already in the evening (sunset was 2 min ago by its offset) at startup.
        {"id": "porch", "alias": "porch", "use_blueprint": bp({
            "lights": [PORCH, CANDLE], "sunset_offset": -2, "off_time": later})},
        # In the evening too, but asleep: restart must not switch it on.
        {"id": "asleep", "alias": "asleep", "use_blueprint": bp({
            "lights": ["switch.asleep_plug"], "sunset_offset": -2, "off_time": later,
            "sleep_toggle": "input_boolean.asleep"})},
        # Off time after midnight: the window wraps, so the evening is still on.
        {"id": "late", "alias": "late", "use_blueprint": bp({
            "lights": ["switch.late"], "sunset_offset": -2, "off_time": "00:30:00"})},
    ]})
    await hass.async_start()
    await asyncio.sleep(1)
    ok = []

    def check(name, cond, detail=""):
        ok.append(bool(cond))
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {detail}"))

    st = lambda e: hass.states.get(e).state

    check("restart before sunset -> tree left on overnight goes off", st(TREE) == "off", calls)
    check("restart inside the evening -> porch + candles on", st(PORCH) == "on" and st(CANDLE) == "on", calls)
    check("restart in the evening, off time after midnight -> on", st("switch.late") == "on", calls)
    check("restart inside the evening but asleep -> off", st("switch.asleep_plug") == "off", calls)

    hass.states.async_set(SLEEP, "on"); await asyncio.sleep(0.3)
    hass.states.async_set(SLEEP, "off"); await asyncio.sleep(0.3)
    check("sleep mode off BEFORE sunset -> tree not switched on", st(TREE) == "off", calls)

    await asyncio.sleep(max(0, (get_astral_event_next(hass, "sunset", dt_util.utcnow() - timedelta(minutes=1))
                                - dt_util.utcnow()).total_seconds()) + 1.5)
    check("sunset -> tree on", st(TREE) == "on", calls)

    hass.states.async_set(SLEEP, "on"); await asyncio.sleep(0.5)
    check("sleep mode on -> tree off", st(TREE) == "off", calls)
    hass.states.async_set(SLEEP, "off"); await asyncio.sleep(0.5)
    check("sleep mode off again in the evening -> tree back on", st(TREE) == "on", calls)

    hass.states.async_set(SEASON, "off"); await asyncio.sleep(0.5)
    check("season toggle off -> tree off", st(TREE) == "off", calls)
    hass.states.async_set(SLEEP, "on"); await asyncio.sleep(0.3)
    hass.states.async_set(SLEEP, "off"); await asyncio.sleep(0.5)
    check("out of season -> sleep mode off does not switch it on", st(TREE) == "off", calls)
    hass.states.async_set(SEASON, "on"); await asyncio.sleep(0.5)
    check("season toggle on in the evening -> tree on", st(TREE) == "on", calls)

    wait = (dt_util.parse_datetime(f"{dt_util.now().date()} {off_at}+00:00") - dt_util.now()).total_seconds()
    await asyncio.sleep(max(0, wait) + 1.5)
    check("off time -> tree off", st(TREE) == "off", calls)

    hass.states.async_set(TREE, "on")  # someone switches it on by hand
    hass.states.async_set(SLEEP, "on"); await asyncio.sleep(0.3)
    hass.states.async_set(TREE, "on")
    hass.states.async_set(SLEEP, "off"); await asyncio.sleep(0.5)
    check("after the off time, sleep mode clearing leaves a hand-switched tree on", st(TREE) == "on", calls)

    await hass.async_stop()
    print(f"\n{sum(ok)}/{len(ok)} passed")
    sys.exit(0 if all(ok) else 1)


asyncio.run(main())

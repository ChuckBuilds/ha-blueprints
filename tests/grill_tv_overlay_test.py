"""Runtime check for grill_tv_overlay.yaml.

Headless Home Assistant with fake temperature sensors, helpers and fake
pipup.show / pipup.dismiss actions (no TV needed).

    pip install homeassistant
    python tests/grill_tv_overlay_test.py        # ~15 s, exits 1 on any FAIL
"""
import asyncio, logging, shutil, sys, tempfile, time
from pathlib import Path
from homeassistant import bootstrap, config_entries, core, loader
from homeassistant.exceptions import HomeAssistantError
from homeassistant.setup import async_setup_component

logging.basicConfig(level=logging.CRITICAL)
REPO = Path(__file__).resolve().parent.parent
CFG = tempfile.mkdtemp(prefix="grill-overlay-bp-test-")
shutil.copytree(REPO / "blueprints" / "automation", Path(CFG) / "blueprints" / "automation" / "ChuckBuilds")
TV = "binary_sensor.living_room_tv_connectivity"
TOGGLE, TOGGLE2 = "input_boolean.grill_overlay", "input_boolean.grill_overlay_minimal"
F = {"device_class": "temperature", "unit_of_measurement": "°F"}
calls = []


async def main():
    hass = core.HomeAssistant(CFG)
    loader.async_setup(hass)
    hass.config.skip_pip = True
    hass.config_entries = config_entries.ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)
    await hass.async_start()

    def rec(name):
        async def handler(call):
            calls.append((name, dict(call.data)))
        return handler

    for svc in ["pipup.show", "pipup.dismiss"]:
        d, s = svc.split(".")
        hass.services.async_register(d, s, rec(svc))

    def temps(dome="262.4", grate="279.0", food="160.2"):
        hass.states.async_set("sensor.dome", dome, F)
        hass.states.async_set("sensor.grate", grate, F)
        hass.states.async_set("sensor.food", food, F)

    temps()
    hass.states.async_set(TV, "on", {"device_class": "connectivity"})
    hass.states.async_set("input_number.target", "225.0", {"unit_of_measurement": "°F"})
    hass.states.async_set("input_number.tolerance", "20.0", {"unit_of_measurement": "°F"})
    hass.states.async_set(TOGGLE, "off")
    hass.states.async_set(TOGGLE2, "off")
    hass.states.async_set("sensor.dome_c", "130", {"device_class": "temperature", "unit_of_measurement": "°C"})

    assert await async_setup_component(hass, "automation", {"automation": [
        {"id": "full", "alias": "full", "use_blueprint": {"path": "ChuckBuilds/grill_tv_overlay.yaml", "input": {
            "overlay_toggle": TOGGLE, "pipup_tv": TV,
            "grill_sensor": "sensor.dome", "grate_sensor": "sensor.grate",
            "food_sensor_1": "sensor.food", "food_label_1": "Chicken",
            "target_entity": "input_number.target", "tolerance_entity": "input_number.tolerance",
            "position": "bottom_left", "refresh": "/30"}}},
        # Only the required inputs, a °C sensor, no target line, fast refresh.
        {"id": "minimal", "alias": "minimal", "use_blueprint": {"path": "ChuckBuilds/grill_tv_overlay.yaml", "input": {
            "overlay_toggle": TOGGLE2, "pipup_tv": TV, "grill_sensor": "sensor.dome_c",
            "target_fixed": 110, "tolerance_fixed": 15, "show_target": False,
            "refresh": "/5", "popup_id": "grill_c"}}},
    ]})
    await asyncio.sleep(0.5)
    ok = []

    def check(name, cond, detail=""):
        ok.append(bool(cond))
        print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {detail}"))

    def took(name, popup="grill_temps"):
        return [d for n, d in calls if n == name and d.get("popup_id") == popup]

    async def refresh():
        calls.clear()
        await hass.services.async_call("automation", "trigger", {"entity_id": "automation.full"}, blocking=True)
        await asyncio.sleep(0.3)
        return took("pipup.show")[-1] if took("pipup.show") else {}

    # --- toggle on: over target
    calls.clear()
    hass.states.async_set(TOGGLE, "on"); await asyncio.sleep(0.5)
    shown = took("pipup.show")
    s = shown[-1] if shown else {}
    # The toggle draws once; a /30 boundary inside the wait may draw again
    # (correct behaviour), so accept repeats as long as they're identical.
    check("toggle on -> pinned, muted popup on the picked TV",
          shown and all(d == shown[0] for d in shown) and s.get("duration") == 0 and s.get("muted") is True
          and s.get("entity_id") == [TV] and s.get("position") == "bottom_left", shown)
    check("262 vs 225 ± 20 -> red, '▲ OVER'",
          s.get("title") == "🔥 Dome 262°F  ▲ OVER" and s.get("title_color") == "#FF3B30"
          and s.get("border_color") == "#FF3B30", s)
    check("message: grate, labelled food, target line",
          s.get("message") == "Grate 279°F  ·  🍗 Chicken 160°F\nTarget 225 ± 20°F", repr(s.get("message")))

    # --- in range / under / missing readings
    hass.states.async_set("input_number.target", "250.0")
    s = await refresh()
    check("target entity changed to 250 -> green '✓'",
          s.get("title") == "🔥 Dome 262°F  ✓" and s.get("title_color") == "#34C759", s)
    temps(dome="200.0")
    s = await refresh()
    check("200 vs 250 ± 20 -> blue '▼ UNDER'",
          s.get("title") == "🔥 Dome 200°F  ▼ UNDER" and s.get("border_color") == "#0A84FF", s)
    temps(dome="unavailable", food="unknown")
    s = await refresh()
    check("grill unavailable -> '—', grey, no badge (no error)",
          s.get("title") == "🔥 Dome —" and s.get("title_color") == "#8E8E93", s)
    check("food unknown -> '—' for that reading only",
          s.get("message", "").startswith("Grate 279°F  ·  🍗 Chicken —"), repr(s.get("message")))
    temps()
    hass.states.async_set("input_number.target", "unavailable")
    hass.states.async_set("input_number.tolerance", "unknown")
    s = await refresh()
    check("target / tolerance entities without a number -> fixed 225 ± 20 used",
          s.get("title") == "🔥 Dome 262°F  ▲ OVER" and s.get("message", "").endswith("Target 225 ± 20°F"), s)

    # --- status uses the unrounded reading
    hass.states.async_set("input_number.target", "225.0")
    hass.states.async_set("input_number.tolerance", "20.0")
    temps(dome="245.4")
    s = await refresh()
    check("245.4 vs 225 ± 20 -> over (not hidden by rounding to 245)",
          s.get("title") == "🔥 Dome 245°F  ▲ OVER", s)

    # --- mixed units are converted to the grill sensor's unit
    temps()
    hass.states.async_set("sensor.dome", "225.0", F)
    hass.states.async_set("input_number.target", "107.2", {"unit_of_measurement": "°C"})
    hass.states.async_set("input_number.tolerance", "10", {"unit_of_measurement": "°C"})
    hass.states.async_set("sensor.food", "100", {"device_class": "temperature", "unit_of_measurement": "°C"})
    s = await refresh()
    check("°C target 107.2 ± 10 (225 ± 18 °F) vs 225 °F grill -> in range",
          s.get("title") == "🔥 Dome 225°F  ✓" and s.get("message", "").endswith("Target 225 ± 18°F"), s)
    check("°C food probe 100 -> shown as 212°F", "🍗 Chicken 212°F" in s.get("message", ""), repr(s.get("message")))
    temps()
    hass.states.async_set("input_number.target", "225.0", {"unit_of_measurement": "°F"})
    hass.states.async_set("input_number.tolerance", "20.0", {"unit_of_measurement": "°F"})

    # --- toggle off
    calls.clear()
    hass.states.async_set(TOGGLE, "off"); await asyncio.sleep(0.5)
    check("toggle off -> popup dismissed by its ID, nothing drawn",
          took("pipup.dismiss") and took("pipup.dismiss")[0].get("entity_id") == [TV] and not took("pipup.show"), calls)
    calls.clear()
    await hass.services.async_call("automation", "trigger", {"entity_id": "automation.full"}, blocking=True)
    await asyncio.sleep(0.3)
    check("refresh soon after turning off -> dismiss re-sent (retry), nothing drawn",
          took("pipup.dismiss") and not took("pipup.show"), calls)
    # Re-create the toggle as "off since 5 minutes ago" (a same-state set
    # keeps last_changed). Those state changes fire the toggle trigger
    # themselves, so let them settle before the check.
    hass.states.async_remove(TOGGLE)
    hass.states.async_set(TOGGLE, "off", timestamp=time.time() - 300)
    await asyncio.sleep(0.5)
    calls.clear()
    await hass.services.async_call("automation", "trigger", {"entity_id": "automation.full"}, blocking=True)
    await asyncio.sleep(0.3)
    check("refresh long after turning off -> nothing sent for this overlay",
          not took("pipup.show") and not took("pipup.dismiss"), calls)

    # --- minimal setup: time-pattern refresh, °C, no extra lines
    calls.clear()
    hass.states.async_set(TOGGLE2, "on"); await asyncio.sleep(6)
    shown = took("pipup.show", "grill_c")
    check("time-pattern refresh keeps redrawing while on", len(shown) >= 2, shown)
    s = shown[-1] if shown else {}
    check("°C sensor -> °C everywhere; 130 vs 110 ± 15 -> over",
          s.get("title") == "🔥 Dome 130°C  ▲ OVER", s)
    check("no optional sensors and target line off -> empty message", s.get("message") == "", repr(s.get("message")))
    check("other overlay's popup ID untouched", not took("pipup.show") and not took("pipup.dismiss"), calls)
    hass.states.async_set(TOGGLE2, "off"); await asyncio.sleep(0.5)

    # --- a slow TV: turning the toggle off mid-draw must still remove the overlay
    hass.services.async_remove("pipup", "show")

    async def slow_show(call):
        calls.append(("pipup.show", dict(call.data)))
        await asyncio.sleep(3)
    hass.services.async_register("pipup", "show", slow_show)
    hass.states.async_set(TOGGLE, "on"); await asyncio.sleep(0.5)
    calls.clear()
    hass.states.async_set(TOGGLE, "off"); await asyncio.sleep(4)
    check("toggle off while a draw is still in flight -> overlay still dismissed", took("pipup.dismiss"), calls)

    # --- TV off / PiPup not running
    errors = []

    class Grab(logging.Handler):
        def emit(self, record):
            if record.levelno >= logging.ERROR:
                errors.append(record.getMessage())
    grab = Grab()
    for name in ("homeassistant.components.automation", "homeassistant.helpers.script"):
        lg = logging.getLogger(name)
        lg.addHandler(grab); lg.setLevel(logging.ERROR)
    hass.services.async_remove("pipup", "show")
    hass.services.async_register("pipup", "show", rec("pipup.show"))
    hass.states.async_set(TV, "off", {"device_class": "connectivity"})
    calls.clear()
    hass.states.async_set(TOGGLE, "on"); await asyncio.sleep(0.5)
    await hass.services.async_call("automation", "trigger", {"entity_id": "automation.full"}, blocking=True)
    await asyncio.sleep(0.3)
    check("TV connectivity off -> nothing sent, nothing logged", not took("pipup.show") and not errors, (calls, errors))
    hass.states.async_set(TV, "on", {"device_class": "connectivity"})
    s = await refresh()
    check("TV back -> next refresh draws again", s.get("title") == "🔥 Dome 262°F  ▲ OVER", s)

    hass.services.async_remove("pipup", "show")

    async def failing_show(call):
        calls.append(("pipup.show", dict(call.data)))
        raise HomeAssistantError("PiPup on the TV is unreachable")
    hass.services.async_register("pipup", "show", failing_show)
    calls.clear(); errors.clear()
    await hass.services.async_call("automation", "trigger", {"entity_id": "automation.full"}, blocking=True)
    await asyncio.sleep(0.3)
    check("call fails while TV still shows online -> run doesn't error out (HA's one step line only)",
          len(took("pipup.show")) == 1 and len(errors) <= 1
          and not any("Error while executing automation" in e for e in errors), (calls, errors))

    await hass.async_stop(force=True)
    print(f"\n{sum(ok)}/{len(ok)} passed")
    sys.exit(0 if all(ok) else 1)


asyncio.run(main())

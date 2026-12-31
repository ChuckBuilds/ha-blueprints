# ha-blueprints

Home Assistant automation blueprints by ChuckBuilds. Click **Import** to add one to your
Home Assistant, then read its guide for setup and testing.

| Blueprint | What it does | Import | Guide |
|---|---|---|---|
| Door-aware auto-lock | Replaces a smart lock's auto-lock: counts down only once the door is closed, restarts on every opening | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsmart_auto_lock.yaml) | [Guide](docs/smart_auto_lock.md) |
| Leak detection + auto shutoff | Leak sensor alerts every phone, then shuts the water main off if nobody answers | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fleak_shutoff.yaml) | [Guide](docs/leak_shutoff.md) |
| Bed-exit bathroom lights | Lights the bathroom when you leave the bed, before the motion sensor can see you | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fbed_exit_bathroom_lights.yaml) | [Guide](docs/bed_exit_bathroom_lights.md) |
| Presence-activated lights | Lights on with presence, off only once every sensor in the area has been clear for the hold time; separate turn-on / turn-off conditions; optional party-mode extended hold | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fpresence_lights.yaml) | [Guide](docs/presence_lights.md) |
| Holiday lights | Christmas tree / holiday plugs on at sunset, off at a set time or when sleep mode turns on | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fholiday_lights.yaml) | [Guide](docs/holiday_lights.md) |
| Noonlight dispatch | Cancellable countdown, then police / fire / medical via Noonlight (Off / Local / Test / Live) | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnoonlight_dispatch.yaml) | [Guide](docs/noonlight.md#noonlight-dispatch-countdown-cancel-offlocaltestlive) |
| Noonlight status tracker | Active / failed / cancelled pushes, after-dispatch cancel button, Noonlight webhooks | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fnoonlight_status_tracker.yaml) | [Guide](docs/noonlight.md#noonlight-status-tracker) |
| Alarm sensor trigger | Doors, windows and motion trip your alarm panel while armed | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Falarm_sensor_trigger.yaml) | [Guide](docs/noonlight.md#alarm-sensor-trigger) |
| Alarm presence arm / disarm | Arms when the people you pick leave (flapping, guest, motion and open-door checks); asks or disarms on arrival | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Falarm_presence_arm_disarm.yaml) | [Guide](docs/noonlight.md#alarm-presence-arm--disarm) |
| Lock doors when armed | Locks the doors once the alarm finishes arming (not during the exit delay); warns about a jammed lock | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Flock_on_arm.yaml) | [Guide](docs/lock_on_arm.md) |
| Sensor health check | Daily (and on outage) report of offline sensors and low batteries for the sensors your alarm depends on | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fsensor_health.yaml) | [Guide](docs/sensor_health.md) |
| Grill temps TV overlay | Pins grill and food temps on an Android TV / Shield / Fire TV while you cook (over the show, no pause); red OVER / blue UNDER when the grill leaves target ± tolerance. Uses PiPup | [![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fgrill_tv_overlay.yaml) | [Guide](docs/grill_tv_overlay.md) |

The four alarm blueprints work together as one system: start with the
[Noonlight alarm suite guide](docs/noonlight.md).

## Other guides

- [Bed-aware sleep mode (Adaptive Lighting safe)](docs/sleep_mode.md): a pattern built from
  helpers and automations, no blueprint to import.

## ESPHome projects

Device configs from my videos. These are not blueprints: copy the YAML into ESPHome instead of
importing it.

| Project | What it does |
|---|---|
| [Genmon ESP32 serial bridge](esphome/genmon-serial-bridge/README.md) | Connects a standby generator's serial port to Genmon over Wi-Fi |

## Importing by URL

If the Import button doesn't work for you: Settings > Automations & scenes > Blueprints >
Import blueprint, and paste the blueprint's GitHub URL from its guide.

## Repository layout

| Folder | Contents |
|---|---|
| `blueprints/automation/` | The blueprint files (these paths are what Home Assistant re-imports from, so they don't move) |
| `docs/` | One guide per blueprint |
| `esphome/` | ESPHome device configs, one folder per project |
| `examples/` | Helpers and example automations in YAML |
| `tests/` | `runtime_test.py` (alarm blueprints), `presence_test.py` (presence arm / disarm), `leak_test.py` (leak shutoff), `auto_lock_test.py` (auto-lock failures), `presence_lights_test.py` (presence lights), `holiday_lights_test.py` (holiday lights), `extras_test.py` (lock when armed, sensor health) and `grill_tv_overlay_test.py` (grill TV overlay), run in a headless Home Assistant |

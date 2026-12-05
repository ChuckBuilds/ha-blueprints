[All blueprints](../README.md)

# Grill temps TV overlay (PiPup)

`blueprints/automation/grill_tv_overlay.yaml`

Pins your grill and food temperatures in a corner of the TV while you cook, on
top of whatever is playing. The game keeps playing underneath: the overlay is
muted text, not a video, so it doesn't take over the screen or pause playback.

```
🔥 Dome 262°F  ▲ OVER                 ← title and border: red over target,
Grate 279°F  ·  🍗 Chicken 160°F         blue under, green ✓ in range
Target 225 ± 20°F
```

It should work on any Android TV, Google TV or Fire TV device the PiPup app
supports, using the
[PiPup fork](https://github.com/mhoogenbosch/PiPup) app and its
[ha-pipup](https://github.com/mhoogenbosch/ha-pipup) integration. It was built
and tested on an NVIDIA Shield (Android 11) with a ChefsTemp ProTemp S1 read by
an ESPHome BLE bridge, but any temperature sensors in Home Assistant work.

- [What you need](#what-you-need)
- [1. Install PiPup on the TV](#1-install-pipup-on-the-tv)
- [2. Install the ha-pipup integration](#2-install-the-ha-pipup-integration)
- [3. Pick your temperature sensors](#3-pick-your-temperature-sensors)
- [4. Create the helpers](#4-create-the-helpers)
- [5. Import the blueprint](#5-import-the-blueprint)
- [Day to day](#day-to-day)
- [Behaviour](#behaviour)
- [Inputs](#inputs)
- [Troubleshooting](#troubleshooting)
- [Security notes](#security-notes)
- [Testing](#testing)

## What you need

| Item | Notes |
|---|---|
| Android TV / Google TV / Fire TV device | On the same network as Home Assistant (or allowed through your firewall on ports 5555 and 7979) |
| Home Assistant 2024.10 or newer for the blueprint | The ha-pipup integration may need a newer version: check the requirements of the release you install (its README and `hacs.json`). This guide was tested with ha-pipup v2.0.1 on Home Assistant 2026.11 |
| PiPup **fork** app on the TV | The original Play Store PiPup is not supported by ha-pipup |
| ha-pipup integration | Via HACS (custom repository) or a manual copy |
| A grill temperature sensor | Any `sensor` with `device_class: temperature` |
| Food probe sensor(s) | Optional, up to two |
| Terminal & SSH app (or any shell with access to `/config`) | Only for the install steps below |

## 1. Install PiPup on the TV

The easiest route is the PiPup release's own `install.sh` / `install.ps1` from a
computer that has `adb`. The route below does the same thing **from Home
Assistant**, with no computer, and **without interrupting what's playing on the
TV**: nothing opens on screen at any point.

### 1a. Turn on network debugging on the TV

On the TV: Settings > Device Preferences > About > tap **Build** 7 times to
unlock Developer options. Then Settings > Device Preferences > Developer options
> turn on **Network debugging** (called **ADB debugging** on Fire TV). Note the
TV's IP address (Settings > Network).

Give the TV a DHCP reservation in your router so its IP doesn't change.

### 1b. Connect Home Assistant to the TV over ADB

Settings > Devices & services > Add integration > **Android Debug Bridge**
(the `androidtv` integration). Enter the TV's IP, port 5555, device class
Android TV (or Fire TV).

The TV shows an **"Allow debugging?"** prompt the first time. Accept it, and tick
**Always allow from this computer**. You now have a
`media_player.android_tv_<ip>` entity and the `androidtv.adb_command`,
`androidtv.upload` and `androidtv.download` actions.

Check it works in Developer tools > Actions:

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50   # your TV
data:
  command: getprop ro.product.model && getprop ro.build.version.release
```

The answer appears in the entity's `adb_response` attribute (Developer tools >
States).

### 1c. Download the APK into Home Assistant

Find the latest **stable** release (not a beta) on
<https://github.com/mhoogenbosch/PiPup/releases> and copy the link to its
`PiPup.apk`. In the Terminal & SSH app:

```sh
mkdir -p /config/www/pipup
wget -O /config/www/pipup/PiPup.apk \
  https://github.com/mhoogenbosch/PiPup/releases/download/v0.31.0/PiPup.apk   # use the latest stable tag
ls -l /config/www/pipup/PiPup.apk
```

`/config/www` is used because `androidtv.upload` may only read from folders in
`allowlist_external_dirs`, and `/config/www` is allowed by default. It is also
served at `/local/`, so the file is deleted again in step 1f.

### 1d. Push and install it in the background

Developer tools > Actions, one at a time:

```yaml
action: androidtv.upload
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  local_path: /config/www/pipup/PiPup.apk
  device_path: /data/local/tmp/PiPup.apk
```

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  command: pm install -r /data/local/tmp/PiPup.apk
```

`adb_response` should say `Success`. A background install doesn't change what's
on screen.

### 1e. Grant the overlay permission and start PiPup without opening it

Android doesn't let an app grant itself "display over other apps", so grant it
over ADB:

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  command: appops set nl.rogro82.pipup SYSTEM_ALERT_WINDOW allow && appops get nl.rogro82.pipup SYSTEM_ALERT_WINDOW
```

The usual way to start PiPup is to open the app, which takes over the screen.
Instead, send its boot receiver the "powered on" signal it already listens for.
That starts PiPup's web server in the background with no app screen:

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  command: >-
    am broadcast -f 0x20 -a android.intent.action.QUICKBOOT_POWERON
    -n nl.rogro82.pipup/.Receiver
```

(`-f 0x20` lets the broadcast reach an app that has never been opened.) Check it
is listening:

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  command: netstat -tln | grep 7979 || echo not-listening
```

PiPup also starts by itself every time the TV boots.

### 1f. Clean up

```yaml
action: androidtv.adb_command
target:
  entity_id: media_player.android_tv_192_168_1_50
data:
  command: rm -f /data/local/tmp/PiPup.apk
```

and in the terminal: `rm -r /config/www/pipup`.

## 2. Install the ha-pipup integration

**With HACS:** HACS > ⋮ > Custom repositories > add
`https://github.com/mhoogenbosch/ha-pipup`, type **Integration**. Install
**PiPup**, then restart Home Assistant. HACS keeps it updated.

**Without HACS:** in the Terminal & SSH app (pin to a release tag; check
<https://github.com/mhoogenbosch/ha-pipup/releases>):

```sh
cd /tmp && rm -rf ha-pipup
git clone --depth 1 --branch v2.0.1 https://github.com/mhoogenbosch/ha-pipup   # latest release tag
mkdir -p /config/custom_components
test ! -e /config/custom_components/pipup && cp -r ha-pipup/custom_components/pipup /config/custom_components/
```

Then Developer tools > YAML > **Check configuration**, and restart Home
Assistant. A manual copy doesn't update itself: repeat these steps (replacing
the folder) to update.

After the restart the TV is discovered under Settings > Devices & services
("PiPup <TV name>"). Click **Add**. Check that `binary_sensor.<tv>_connectivity`
is **on** and `binary_sensor.<tv>_permission_problem` is **off**.

Send a short test pop-up (Developer tools > Actions):

```yaml
action: pipup.show
target:
  entity_id: binary_sensor.living_room_tv_connectivity
data:
  title: Test
  message: Hello from Home Assistant
  duration: 8
  position: top_right
```

The ha-pipup app updates itself through its `update.<tv>_pipup_app` entity. Its
**Automatic updates** switch is off by default, which keeps the TV on the
version you tested.

## 3. Pick your temperature sensors

| Line | Typical sensor |
|---|---|
| Grill (compared to target) | Dome / pit / ambient temperature |
| Second grill line (optional) | A probe's ambient sensor at grate level |
| Food 1, Food 2 (optional) | Probe food temperatures |

Dome and grate temperatures usually differ: on a kamado the grate can read 20 °F
or more off the dome. Neither is wrong. The grate number is closer to what the
food sees; the dome number is what most recipes mean by "cook at 275".

### If your grill sensor misbehaves

BLE bridges sometimes report a placeholder (0 °C, which shows as **32 °F**) or a
one-off spike (e.g. 117,000 °F) when they connect. Fix it at the source if you
can. For an ESPHome sensor, drop impossible values with a filter:

```yaml
    filters:
      # Drop placeholder/garbage frames (values are in °C)
      - lambda: |-
          if (x < 1.0f || x > 600.0f) return {};
          return x;
```

Until then (or if you can't change the device), use the cleaned-up template
sensor in [`examples/grill_tv_overlay.yaml`](../examples/grill_tv_overlay.yaml),
which holds the last good reading. Readings already saved in history stay in
your graphs until they age out.

## 4. Create the helpers

Settings > Devices & services > Helpers > Create helper, or paste
[`examples/grill_tv_overlay.yaml`](../examples/grill_tv_overlay.yaml) as a
package.

| Helper | Type | Used for |
|---|---|---|
| Grill overlay | Toggle | Turns the overlay on and off |
| Grill dome target | Number (box), e.g. 225 °F | The temperature you're holding |
| Grill dome tolerance | Number (box), e.g. 20 °F | How far off before the warning |

The target and tolerance helpers are optional: the blueprint has fixed values
too. Helpers let you change them per cook from a dashboard. If your cook app
exposes its target as an entity, point the blueprint at that instead.

## 5. Import the blueprint

[![Import](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FChuckBuilds%2Fha-blueprints%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fgrill_tv_overlay.yaml)

or Settings > Automations & scenes > Blueprints > Import blueprint, and paste:

    https://github.com/ChuckBuilds/ha-blueprints/blob/main/blueprints/automation/grill_tv_overlay.yaml

Create an automation from it, pick your toggle, the TV's **Connectivity**
sensor and your temperature sensors, and save. Turn
the toggle on: the overlay appears within one refresh.
[`examples/grill_tv_overlay.yaml`](../examples/grill_tv_overlay.yaml) shows the
YAML form.

## Day to day

Put the controls on a dashboard:

```yaml
type: entities
title: Grill
entities:
  - entity: input_boolean.grill_overlay
  - entity: input_number.grill_dome_target
  - entity: input_number.grill_dome_tolerance
  - entity: sensor.grill_dome_temp
```

- **On / off:** the toggle (or a voice assistant: "turn on grill overlay").
- **Change target or tolerance:** the TV updates on the next refresh.
- **Move or restyle it:** edit the automation's Look and refresh section.
- **Clear a stuck pop-up:** press the TV's **Dismiss popup** button entity, or
  run `pipup.dismiss`.

## Behaviour

| Situation | What happens |
|---|---|
| Toggle turns on | Overlay drawn within one refresh, pinned (`duration: 0`) |
| Every refresh while on | Same popup ID re-sent, so it updates in place without flicker |
| Grill above target + tolerance | Title and border red, `▲ OVER` (compared unrounded: 245.4 against 225 ± 20 is over) |
| Grill below target - tolerance | Title and border blue, `▼ UNDER` |
| Grill in range | Title and border green, `✓` |
| A sensor is unknown / unavailable | That reading shows `—`; the rest keeps working |
| Toggle turns off | Overlay dismissed; for the next 2 minutes each refresh re-sends the dismiss while the TV is online, in case the first was missed or failed (the popup is pinned and never expires by itself) |
| TV asleep or PiPup not running (Connectivity off) | Nothing is sent or logged; the overlay is redrawn on the first refresh after it's back |
| A call fails while Connectivity still says on | That refresh is skipped (Home Assistant logs one line); the next one retries |
| Toggle turned off while a draw is still in flight (slow TV) | Runs are queued in order, so the dismiss still happens and no late refresh redraws it |
| Home Assistant restarts with the toggle on | Overlay redrawn on the first refresh |

## Inputs

| Input | Default | Notes |
|---|---|---|
| Overlay on/off | - | `input_boolean` or `switch` |
| TV (PiPup) | - | The TV's PiPup **Connectivity** sensor; drawing pauses while it's off |
| Grill temperature | - | Compared to the target. Its unit (°F / °C) is used for every line: other sensors and the target / tolerance entities are converted to it (a tolerance is scaled as a difference, not offset) |
| Grill label | Dome | |
| Second grill temperature / label | - / Grate | Optional, shown for reference |
| Food probe 1 / label | - / Food | Optional |
| Food probe 2 / label | - / Food 2 | Optional |
| Target temperature entity | - | Optional `input_number` / `number` / `sensor` |
| Fixed target | 225 | Used when no target entity is set, or it isn't a number; in the grill sensor's unit |
| Tolerance entity | - | Optional |
| Fixed tolerance (±) | 20 | In the grill sensor's unit |
| Show the target line | on | |
| Position | Top right | Nine positions |
| Refresh every | 10 s | 5 / 10 / 15 / 30 s |
| Over / under / in-range colors | red / blue / green | Hex colors |
| Popup ID | `grill_temps` | Change only to run two overlays on one TV |

## Troubleshooting

| Symptom | Fix |
|---|---|
| Nothing appears | Check `binary_sensor.<tv>_connectivity` is on (the overlay waits for it). If `binary_sensor.<tv>_permission_problem` is on, run `pipup.fix_permission` or repeat the `appops` command in step 1e. Open the automation's traces to see the rendered text and any error. |
| Overlay gone after the TV restarted | PiPup starts on boot. If it didn't, press the TV's **Reload** button entity or run `pipup.launch_app` (note: that opens the app screen), or repeat the broadcast in step 1e. |
| Grill shows 32 °F, or graphs spike to huge numbers | Placeholder or garbage readings from the sensor; see [If your grill sensor misbehaves](#if-your-grill-sensor-misbehaves). |
| Dome and grate disagree by 20 °F or more | Normal; see [step 3](#3-pick-your-temperature-sensors). |
| The show pauses when a pop-up appears | Pop-ups with live video and sound can pause apps on some TVs. This overlay is muted text and shouldn't; if it does, check `muted` wasn't removed. |
| `androidtv` asks for debugging again | The TV forgot the key (factory reset, or "Revoke USB debugging authorizations"). Accept the prompt again. |

## Security notes

- **Network debugging** lets any device the TV has approved control it fully.
  Only approve devices you own, and keep the TV on a trusted network or VLAN.
  The Android Debug Bridge integration needs it left on.
- **PiPup** runs a small web server on the TV (port 7979) so Home Assistant can
  send pop-ups. Unless PiPup's own settings restrict it, other devices on the
  same network can send it pop-ups too. Keep the TV on a network you trust.
- Both projects are third-party; you're trusting their maintainers' code. Pin
  to stable releases and leave automatic updates off if you want to review
  changes first.
- Delete the APK from `/config/www` after installing: that folder is served by
  Home Assistant at `/local/`.

## Testing

`python tests/grill_tv_overlay_test.py` runs the blueprint in a headless Home
Assistant with fake sensors and fake `pipup.show` / `pipup.dismiss` actions, and
checks the colors, the over / under / in-range states, missing sensors, the
target entity and fallback, unrounded comparison, mixed °F / °C conversion,
dismissing (including mid-draw on a slow TV, and the 2-minute retry), and that
an offline TV gets no calls and no log spam.

On a real TV, with the grill at, say, 262 and a tolerance of 20: set the target
below 242 (grill above target + tolerance: red ▲ OVER), then above 282 (grill
below target - tolerance: blue ▼ UNDER), then to 262 (green ✓), and turn the
toggle off (overlay gone).

[All blueprints](../README.md)

# Holiday lights: sunset to bedtime

`blueprints/automation/holiday_lights.yaml`

Switches the plugs you pick (Christmas tree, porch, window candles) on at
sunset and off at a set time, or as soon as sleep mode turns on, whichever
comes first. Works with smart plugs (`switch`) and lights.

| Event | What happens |
|---|---|
| Sunset (plus offset) | On, unless sleep mode is on or the season toggle is off |
| Off time | Off |
| Sleep mode turns on | Off, even if it's before the off time |
| Sleep mode turns off between sunset and the off time | Back on (a mis-pressed goodnight button) |
| Sleep mode turns off any other time (the morning) | Nothing: a tree switched on by hand stays on |
| Season toggle off / on | Off / on (on only between sunset and the off time) |
| Home Assistant starts | On if it's between sunset and the off time and nobody is asleep, otherwise off (catches an off time missed during an update) |

| Input | Default | Notes |
|---|---|---|
| Plugs / lights | - | One or more `switch` or `light` entities, all switched together |
| Sunset offset | 0 | Minutes; negative is before sunset |
| Off time | 23:00 | A time after midnight (e.g. 01:00) counts as that night |
| Sleep mode toggle | - | Optional. The `input_boolean` your goodnight button sets, e.g. `input_boolean.sleepmode` from the [sleep mode pattern](sleep_mode.md) |
| Holiday season toggle | - | Optional. An `input_boolean` that must be on; flip it off on January 6th and keep the automation for next year |

## Notes

- One automation per off time. If the porch should stay on later than the
  tree, make two automations from the blueprint.
- Sleep mode is the house's state, not a button press, so anything that sets
  it (bedside button, dashboard, voice, bed sensors) turns the lights off.
- Between sunset and the off time the blueprint only uses the sun's next
  setting time, which after sunset is tomorrow's. It steps that back a day
  with 10 minutes of slack, so a restart or sleep-mode change in the first few
  minutes after your offset sunset can count as evening slightly early.

Test: `python tests/holiday_lights_test.py` (puts Home Assistant where the
real sunset is seconds away, so the actual sun and time triggers fire).

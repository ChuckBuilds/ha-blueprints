# Genmon ESP32 serial bridge

Connects a standby generator's serial port to your network with an ESP32, so
[Genmon](https://github.com/jgyates/genmon) can run on a server indoors instead of on a
Raspberry Pi inside the generator. Works with
[generators Genmon supports](https://github.com/jgyates/genmon).

Based on [gregmac/Genmon-ESP32-Serial-Bridge](https://github.com/gregmac/Genmon-ESP32-Serial-Bridge),
which also has a wiring diagram, Genmon settings and a Home Assistant dashboard.

## Files

| File | What it is |
|---|---|
| [`genmon-serial-bridge.yaml`](genmon-serial-bridge.yaml) | The ESPHome config |
| [`secrets.example.yaml`](secrets.example.yaml) | The secrets it needs, with placeholders |

## Hardware

- Lonely Binary ESP32 WROOM-32UE (external antenna) and PinPulse shield
- MAX3232 RS232-to-TTL converter
- Optional: DS18B20 temperature probes with a 4.7k pull-up resistor

## ESP32 pins

| ESP32 pin | Connects to |
|---|---|
| GPIO17 (TX) | MAX3232 TTL in |
| GPIO16 (RX) | MAX3232 TTL out |
| GPIO4 | DS18B20 data (optional) |
| GPIO2 | The board's own RGB LED |

These differ from the original project, which uses GPIO1 and GPIO22. If you use a different
board, check its pinout and change the pins in the YAML.

## Setup

1. In ESPHome, create a new device and replace its YAML with
   [`genmon-serial-bridge.yaml`](genmon-serial-bridge.yaml).
2. Add the lines from [`secrets.example.yaml`](secrets.example.yaml) to your ESPHome secrets
   and fill in your own values. Make an API key with `openssl rand -base64 32`.
3. Flash over USB the first time. Later updates can go over Wi-Fi.
4. In Genmon, set the serial server address to the ESP32's IP and the port to `6638`.
   Give the ESP32 a fixed IP in your router so this keeps working.

## Good to know

- **Keep it on a network you trust.** The serial port (6638) and the web page (80) have no
  password, and the web page also accepts firmware uploads. Don't forward either one to the
  internet.
- **Two temperature probes:** the YAML starts with a single test probe. Once both are
  connected, copy their addresses from the boot log into the commented-out section.
- **Quieter logs:** once Genmon is talking reliably, comment out the `debug:` block under `uart:`.
- **No temperature probes or RGB LED?** Delete the `one_wire:` and `dallas_temp` entries, or
  the `light:` section.

## Changes from the original

- Generator link moved to GPIO16/17, so USB logging keeps working
- Uses the SONOFF-Technologies copy of the stream server component
- Current ESPHome syntax for OTA updates and temperature probes, plus an encrypted API
- Onboard RGB LED added as a light

## License

The files in this folder are under the [Mozilla Public License 2.0](LICENSE), the same as the
original project.

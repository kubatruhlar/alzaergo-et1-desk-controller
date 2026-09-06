> **⚠️ Safety disclaimer:** This is an unofficial DIY project supplied **as is**, without warranty. Desk-control wiring can damage the controller, desk, or connected equipment. Check every connection, test with the desk clear of obstacles, and use it at your own risk.

# AlzaErgo ET1 Desk Controller for Home Assistant

![Example Home Assistant tile card](tile_card.png)

Turn an **AlzaErgo ET1** height-adjustable desk into a Home Assistant device. The configuration reads the desk height and handset lock state over UART, and provides controls for moving the desk, stopping it, selecting a target height, unlocking the handset, and recalling stored positions.

This project is an adaptation of [richard-kramer/exeta-desk-controller](https://github.com/richard-kramer/exeta-desk-controller) for the AlzaErgo ET1. See [UPSTREAM.md](UPSTREAM.md) for attribution and the upstream relationship.

## Hardware and wiring

The supplied ESPHome configuration targets a **Generic ESP32 CH340 USB-C Wi-Fi development board** (`esp32dev` / ESP-WROOM-32). The board pinout is included below; the original board reference is available at [manuals.plus](https://manuals.plus/asin/B0DBW6R8SJ).

[![ESP32 CH340 USB-C development-board pinout](pinout_diagram.png)](https://manuals.plus/asin/B0DBW6R8SJ)

The photo below identifies the numbered JST connector and wire colors. Its pin numbering is the source of truth for this table.

![Numbered JST desk connector](jst_connector.png)

| JST pin | Color | ESP32 board pin | Role |
| --- | --- | --- | --- |
| 1 | 🟠 Copper | VIN | Supply |
| 2 | 🟤 Brown | GND | Common ground |
| 3 | ⚫ Black | - | Not connected |
| 4 | ⚪ White | D16 / GPIO16 | UART RX |
| 5 | 🔴 Red | D25 / GPIO25 | Desk control D1 |
| 6 | 🟣 Purple | D26 / GPIO26 | Desk control D2 |
| 7 | 🟢 Green | D27 / GPIO27 | Desk control D3 (open-drain) |
| 8 | 🟡 Yellow | D14 / GPIO14 | Desk control D4 (open-drain) |

The desk-interface pin labelled `PIN3` and the **Timer** connection are intentionally unused. GPIO17 is configured as the UART TX pin but has no physical desk-interface wire in this build.

The wiring between these pins and the desk controller is specific to this build. Do not assume that a desk connector is safe to connect to 3.3 V ESP32 GPIO directly; use appropriate interfacing and verify the signals before powering the controller.

## What it exposes

After ESPHome connects to Home Assistant, the configuration provides:

- a `Desk` cover for raise, lower, stop, and position controls;
- a height number entity for setting a target height from min to max;
- live height and display entities, plus a separate settled-height sensor for Home Assistant history;
- a desk input lock entity; and
- buttons for the desk's stored positions 1, 2, and 3.

The default dimensions are set in `substitutions` at the top of [the ESPHome configuration](esphome/alzaergo_et1_desk_controller.yaml). Adjust the minimum height, maximum height, desktop thickness, and stop tolerances to match the physical desk before relying on target-height moves.

## Install with ESPHome

1. Install the [ESPHome](https://esphome.io/) add-on in Home Assistant and open its dashboard.
2. Copy or import [esphome/alzaergo_et1_desk_controller.yaml](esphome/alzaergo_et1_desk_controller.yaml) into ESPHome. The configuration downloads this repository's external component automatically.
3. Add `wifi_ssid`, `wifi_password`, and `api_encryption_key` to your ESPHome `secrets.yaml` (or replace the secret references with your own values).
4. Review the `substitutions` and pin mapping, then connect the ESP32 over USB-C and choose **Install** in ESPHome. Select the local USB/serial upload option for the first flash.
5. After the device appears in Home Assistant, add it through the ESPHome integration and test each command with the desk unobstructed.

## Home Assistant history

The live entities update frequently while the desk moves. To avoid filling Recorder history with those updates, use the **File editor** app in Home Assistant to merge [home_assistant/configuration.yaml](home_assistant/configuration.yaml) into your existing `configuration.yaml`.

Update the example entity IDs to the IDs from your own Home Assistant instance, keep `sensor.*_desk_height_history` recorded, validate the YAML, and restart Home Assistant. Do not create a second `recorder:` section if one already exists-merge the `exclude.entities` entries into it instead.

## Dashboard tile card

The compact dashboard card shown below uses [Nerwyn's custom-card-features](https://github.com/Nerwyn/custom-card-features) for its action buttons and height slider. Install that custom card through HACS, then add [home_assistant/tile_card.yaml](home_assistant/tile_card.yaml) as a manual card and replace every example entity ID with yours.

The three preset buttons recall the positions stored in the desk controller. Configure those positions with the physical handset before using them from Home Assistant.

## Credits

The original controller design and approach come from [richard-kramer/exeta-desk-controller](https://github.com/richard-kramer/exeta-desk-controller). This repository adapts that work for the AlzaErgo ET1 and the ESP32 board described above.

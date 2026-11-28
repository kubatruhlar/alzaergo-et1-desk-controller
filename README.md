# AlzaErgo ET1 Desk Controller

Give your AlzaErgo ET1 standing desk a home on your dashboard. Set a height in centimetres, recall one of the handset’s three saved positions, or raise, lower, and stop the desk from Home Assistant. An ESP32 reads height and lock state from the handset over UART and operates its button lines through ESPHome.

<a href="media/tile_card.png"><img src="media/tile_card.png" width="420" alt="Home Assistant tile showing desk height, movement controls, a height slider, and three presets"></a>

## What you need

- An AlzaErgo ET1 desk with the handset shown in the build photos.
- An **ESP32 board with Wi-Fi and USB-C** (`esp32dev`), wire, and suitable connectors for the handset’s eight-pin JST connection. [ESP32 board reference](https://manuals.plus/asin/B0DBW6R8SJ)
- A USB **data** cable for the first flash, a computer, and 2.4 GHz Wi-Fi reachable from Home Assistant.
- A working Home Assistant installation and basic soldering, wiring, and YAML skills.

> ⚠️ Safety disclaimer: This is an unofficial DIY project supplied as is, without warranty. Desk-control wiring can damage the controller, desk, or connected equipment. Check every connection, test with the desk clear of obstacles, and use it at your own risk.

## Setup

Start with a USB flash, then connect the desk wiring and bring it into Home Assistant. The five steps below take you through the whole setup.

### 1. Install ESPHome Device Builder

On Home Assistant OS, open **Settings → Apps → Install app**, find **ESPHome Device Builder**, and select **Install → Start → Open Web UI**. Older Home Assistant versions call apps *add-ons*. Device Builder compiles the YAML configuration into firmware and installs it on the ESP32. See the [official installation guide](https://esphome.io/install/) for the app link or a desktop/Docker installation if you run Home Assistant Container.

### 2. Prepare the firmware

1. Download the [desk firmware YAML](esphome/alzaergo_et1_desk_controller.yaml). In Device Builder, choose **Create device → Import from File** and select it. If your version lacks that option, create an ESP32 device and replace its generated YAML with this file. With the Home Assistant app, the configuration files live in `/config/esphome/`.
2. Add the following entries to Device Builder’s `secrets.yaml` (in the same configuration directory). Use your 2.4 GHz Wi-Fi credentials and generate an API key with `openssl rand -base64 32`. Keep these values private.

   ```yaml
   wifi_ssid: "Your Wi-Fi name"
   wifi_password: "Your Wi-Fi password"
   api_encryption_key: "Your generated base64 key"
   ```

3. Review `substitutions` using the table below. Keep `board: esp32dev` and the GPIO assignments for the board and wiring shown here. If you change `esphome.name`, use a unique device name; the default is `alzaergo-table`.
4. Save the file and run **Validate** from the device menu. ESPHome downloads the [desk component](esphome/components/alzaergo_et1_desk_state) from this repository when building, so the build host needs internet access.

| Firmware setting | Default | What it controls |
| --- | --- | --- |
| `min_height` / `max_height` | 62 / 128 cm | Lowest and highest handset readings. These set the target range and map it to 0–100% cover position. |
| `desktop_height` | 3.5 cm | Desktop thickness shown in parentheses on the tile. At a handset reading of 67.9 cm, the tile reads `67.9 cm (+3.5 cm)` and the numeric height remains 67.9 cm. |
| `moving_up_stop_delta` / `moving_down_stop_delta` | 0.5 / 0.7 cm | How far before a numeric target to release the controls when travelling up or down. Tune these if the desk consistently overshoots or stops short. |

### 3. Flash the ESP32 over USB

1. Leave all desk wiring disconnected. Connect the ESP32 to your laptop or desktop with a USB data cable. **This computer does not need to run Home Assistant.**
2. On that same computer, open Home Assistant in **Chrome or Edge**, open ESPHome Device Builder, and choose **Install → the browser USB option**. Select the ESP32’s serial port when prompted. Home Assistant can be running on a separate machine, such as a Raspberry Pi or Home Assistant Green.

   Alternatively, plug the ESP32 directly into the **machine running Home Assistant**. In Device Builder’s **Install** menu, select that machine’s USB/serial port instead of the browser USB option. Either method works; choose whichever is more convenient.

3. If Device Builder cannot flash through its own page, choose **Manual download**, select the **factory** firmware for the initial flash, then install the downloaded file through [ESPHome Web](https://web.esphome.io/) in Chrome or Edge. See [ESPHome’s flashing guide](https://esphome.io/guides/faq/#i-cant-get-installation-over-usb-to-work) if the serial port does not appear or the board needs to be put into programming mode.
4. After flashing, let the board restart and check its logs for a Wi-Fi connection and IP address. Then disconnect USB before wiring it to the desk. Later firmware updates can be installed wirelessly from Device Builder.

### 4. Connect the ESP32 to the desk

Unplug the desk from mains power before opening the handset or making connections. The ESP32 connects to the handset’s low-voltage wiring; keep the original handset connected to the desk controller. See the [front control panel](media/control_panel_front.png), [back control panel](media/control_panel_back.png), and [wired ESP32](media/esp.png) photos.

The connection is a **Y split at the handset’s eight-pin JST connector**. In this build, each used connector terminal holds two wires: the original desk wire and an added wire running to the ESP32 pin listed below. Keep every original wire in its existing numbered position and add the ESP32 wire to that same terminal. Add branches for pins **1, 2, and 4–8**; pin **3** keeps its original wire only. This lets the handset and ESP32 share the connections.

Verify the supply voltage is suitable for your board’s VIN and the signal levels are compatible with its 3.3 V GPIO; add suitable interfacing where needed. Connect the wires according to the table below, including the common ground. Insulate exposed connections and secure the wiring so desk movement cannot pull it loose.

Match the connector orientation to the numbered photo before identifying pins. The wire colours below are from this build.

<a href="media/jst_connector_pinout_diagram.png"><img src="media/jst_connector_pinout_diagram.png" width="760" alt="Eight-pin JST connector numbered from left to right beside the ESP32 with its matching pins marked"></a>

| JST pin | Wire colour | ESP32 pin | Function |
| --- | --- | --- | --- |
| 1 | 🟠 Copper | VIN | Board supply |
| 2 | 🟤 Brown | GND | Common ground |
| 3 | ⚫ Black/gray | — | Unused by ESP32 |
| 4 | ⚪ White | GPIO16 | UART RX from the handset, 9600 baud |
| 5 | 🔴 Red | GPIO25 | Desk control D1 |
| 6 | 🟣 Purple | GPIO26 | Desk control D2 |
| 7 | 🟢 Green | GPIO27 | Desk control D3, open-drain |
| 8 | 🟡 Yellow | GPIO14 | Desk control D4, open-drain |

Leave the handset’s Timer connection and the ESP32’s GPIO17 unwired. The firmware declares GPIO17 as UART TX and uses GPIO16 to receive desk data.

With USB disconnected and the wiring checked, reassemble the handset, reconnect desk power, and confirm that the physical controls still work. The handset supply connected to VIN powers the ESP32 in this build.

### 5. Add to Home Assistant and test

1. Open **Settings → Devices & services** and configure the discovered ESPHome device. If discovery does not appear, choose **Add integration → ESPHome** and enter the IP address from the logs, or `alzaergo-table.local` if your network resolves it. Enter the API encryption key from `secrets.yaml` when prompted.
2. With the desk clear, move it briefly using the physical handset and check that the live height follows. Then test **raise → stop → lower → stop** from Home Assistant before trying a target height.
3. Save positions 1, 2, and 3 on the physical handset, then test the corresponding preset buttons. Movement and preset commands automatically unlock a locked handset.

The integration exposes a **Desk** cover for raise, lower, stop, and percentage position, a **height** number for targets in 0.1 cm steps, a **handset lock**, and **three preset buttons**, plus live height, display, and settled-height sensors. You’re ready to use the desk from its device page. If you’d like everything in one compact card, the next section has you covered.

## Dashboard and history

### Dashboard tile

1. Open **Settings → Marketplace**, search for [Custom Features for Home Assistant Cards](https://github.com/Nerwyn/custom-card-features), install it, and reload your browser. The [Marketplace](https://www.home-assistant.io/integrations/marketplace/) is built into Home Assistant from 2026.11 and replaces HACS; on older versions, install the card through HACS.
2. Add a **Manual** card to your dashboard and paste the [tile card YAML](home_assistant/tile_card.yaml). Replace the example entity IDs throughout with the IDs from your ESPHome device page.
3. If you changed the firmware height limits, update the slider range and the three preset range checks in the card. To highlight the active preset, replace each `{% set preset = 0 %}` with that preset’s handset height in centimetres.

### Height history

The live height sensor and display update as the desk moves. The separate `desk_height_history` sensor publishes the final reading after one second without a height change. Tap the tile’s name or icon to open that history.

To record settled heights and skip intermediate updates, merge the [Recorder example](home_assistant/configuration.yaml) into your Home Assistant `configuration.yaml`. Use your own entity IDs, merge the four exclusions into any existing `recorder.exclude.entities` list, and keep the history sensor recorded. Validate the configuration and restart Home Assistant.

## Credits

Adapted from [Richard Kramer’s Exeta Desk Controller](https://github.com/richard-kramer/exeta-desk-controller). This version adds the ET1 wiring, ESPHome configuration, and Home Assistant dashboard shown above. [Upstream attribution](UPSTREAM.md)

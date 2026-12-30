# AMT AGM 2026 — Digital Oil Lamp

This is the supplied AMT AGM 2026 source snapshot, kept separate from the original
20-lamp Yathra 2026 installation. The controller firmware and preview retain the
original pin mapping and behavior; only Wi-Fi credentials have been externalized.

## Files

- `mega.txt` — Arduino Mega firmware for 31 logical lamp channels.
- `esp.txt` — ESP32 firmware, local HTTP interface and OLED status.
- `AMT_WEB_DASHBOARD_PREVIEW.html` — standalone interactive UI preview. It simulates
  toggles locally and does not send commands to the controller.

## Local setup

For the ESP32, copy the root `wifi_config.example.h` into your local ESP32 sketch
directory as `wifi_config.h` and fill in the network credentials locally. The
populated header is ignored by Git; never upload it to this public repository.
Copy each firmware text file into its corresponding Arduino sketch separately.
The ESP32 requires its Arduino board support package and the Adafruit GFX and
SSD1306 libraries. Its optional `/background.jpg` SPIFFS asset was not supplied;
the dashboard has a dark fallback background. The Mega uses SoftwareSerial.

The 31 channel IDs use an identical ordered pin array in both supplied sketches.
The dashboard hides channels 13, 15, 16, 26, 29, 30 and 31, so 24 lamp controls
are visible. Hidden channels still exist in the firmware. This is not the
Yathra 2026 pin mapping.

## Validation and limitations

- Run `python3 amt_agm_2026/validate_source.py` from the repository root
  to check firmware and preview channel counts, pin labels and hidden IDs.
  The checker also rejects overlapping literal Mega lamp, relay and serial pin
  assignments, and overlapping ESP32 serial and I2C pins. This checks only the
  explicit source declarations, not actual wiring or board electrical suitability.
- Run `node --test amt_agm_2026/validate_dashboard.cjs` from the repository
  root (Node.js 18+ required; no packages needed). This checks the preview
  toggles without network access and the ESP32 page's URL construction and
  network-error rollback using simulated browser objects. It sends no real
  requests and does not confirm physical lamp state.
- The initial review also passed host C++ tests with simulated GPIO, serial and
  HTTP APIs. These checks do not replace actual Arduino board compilation or
  physical integration tests.
- The HTTP toggle route has no authentication; keep it on an isolated, trusted
  local network. Do not expose it publicly or forward its port.
- The web UI's optimistic state is not a confirmation of physical lamp state.
  The controller does not send hardware acknowledgements, and the initial
  browser state can differ from actual lamp state. The supplied Mega serial
  reader combines commands if multiple lines arrive together (confirmed with
  simulated serial input). Resolve and verify this behavior before live use.
- Treat this as an unverified source snapshot, not a production-ready firmware
  release. The installation controls a relay; electrical installation and
  mains-voltage operation require qualified inspection and testing. Do not
  energize the relay or mains loads based only on this source review.

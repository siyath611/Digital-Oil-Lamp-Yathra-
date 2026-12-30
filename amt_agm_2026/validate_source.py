"""Check AMT AGM snapshot mapping and preview metadata without hardware."""
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def pins(source, array):
    match = re.search(rf"\b{array}\s*\[\s*\]\s*=\s*\{{([^}}]+)\}}", source)
    if not match:
        raise ValueError(f"Missing {array} array")
    return [int(part.strip()) for part in match.group(1).split(",") if part.strip()]

def count(source):
    match = re.search(r"\bnumToggles\s*=\s*(\d+)\s*;", source)
    if not match:
        raise ValueError("Missing numToggles")
    return int(match.group(1))

class Preview(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag != "button" or "button" not in attrs.get("class", "").split():
            return
        lamp = int(attrs["id"].removeprefix("button"))
        if lamp in self.buttons:
            raise ValueError(f"Duplicate lamp {lamp}")
        self.buttons[lamp] = attrs

def require(condition, message):
    if not condition:
        raise ValueError(message)

def literal_roles(source, pattern, description):
    """Read the current sketches' explicit numeric pin declarations."""
    matches = re.findall(pattern, source, re.MULTILINE)
    require(len(matches) == 1, f"Expected one literal {description} declaration")
    match = matches[0]
    return tuple(int(pin) for pin in (match if isinstance(match, tuple) else (match,)))

def distinct_roles(board, roles):
    assigned = {}
    for role, pin in roles:
        require(pin not in assigned,
                f"{board} pin {pin} used by both {assigned.get(pin)} and {role}")
        assigned[pin] = role

def validate_pin_roles(mega, esp, mega_pins):
    # The ESP32 ledPins array is display metadata for Mega pins, not ESP32 GPIOs.
    relay, = literal_roles(mega, r"^\s*const\s+int\s+RELAY_PIN\s*=\s*(\d+)\s*;",
                            "Mega relay pin")
    mega_rx, mega_tx = literal_roles(
        mega, r"^\s*SoftwareSerial\s+mySerial\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*;",
        "Mega SoftwareSerial RX/TX")
    require(all(0 <= pin <= 53 for pin in (relay, mega_rx, mega_tx)),
            "Invalid Mega relay or SoftwareSerial pin")
    distinct_roles("Mega", [(f"lamp {i}", pin) for i, pin in enumerate(mega_pins, 1)] +
                   [("relay", relay), ("SoftwareSerial RX", mega_rx), ("SoftwareSerial TX", mega_tx)])

    esp_rx, esp_tx = literal_roles(
        esp, r"^\s*Serial1\.begin\(\s*\d+\s*,\s*SERIAL_8N1\s*,\s*(\d+)\s*,\s*(\d+)\s*\)\s*;",
        "ESP32 Serial1 RX/TX")
    sda, scl = literal_roles(esp, r"^\s*Wire\.begin\(\s*(\d+)\s*,\s*(\d+)\s*\)\s*;",
                             "ESP32 Wire SDA/SCL")
    distinct_roles("ESP32", [("Serial1 RX", esp_rx), ("Serial1 TX", esp_tx),
                            ("Wire SDA", sda), ("Wire SCL", scl)])

def main():
    mega = (ROOT / "mega.txt").read_text(encoding="utf-8")
    esp = (ROOT / "esp.txt").read_text(encoding="utf-8")
    mega_pins = pins(mega, "ledPins")
    esp_pins = pins(esp, "ledPins")
    n = count(mega)
    require(n == count(esp) == len(mega_pins) == len(esp_pins),
            "Channel counts differ")
    require(mega_pins == esp_pins, "Mega and ESP32 pin order differ")
    require(len(set(mega_pins)) == n, "Duplicate Mega pins")
    require(all(0 <= pin <= 53 for pin in mega_pins), "Invalid Mega pin")
    validate_pin_roles(mega, esp, mega_pins)
    hidden = pins(esp, "hiddenToggles")
    require(len(set(hidden)) == len(hidden) and all(1 <= i <= n for i in hidden),
            "Invalid or duplicate hidden channel IDs")
    visible = set(range(1, n + 1)) - set(hidden)
    preview = Preview()
    preview.feed((ROOT / "AMT_WEB_DASHBOARD_PREVIEW.html").read_text(encoding="utf-8"))
    require(set(preview.buttons) == visible, "Preview channel IDs differ from firmware")
    for i, attrs in preview.buttons.items():
        require(attrs.get("data-label") == f"Lamp {i} (Pin {mega_pins[i - 1]})",
                f"Lamp {i} pin label differs")
        require(attrs.get("data-state") == "OFF", f"Lamp {i} default state differs")
        require(attrs.get("onclick") == f"sendToggle({i})", f"Lamp {i} handler differs")
    require('#include "wifi_config.h"' in esp, "Missing local configuration include")
    require(re.search(r"\bssid\s*=\s*WIFI_SSID\s*;", esp), "SSID not externalized")
    require(re.search(r"\bpassword\s*=\s*WIFI_PASSWORD\s*;", esp), "Password not externalized")
    print(f"PASS: {n} unique matching channels, {len(hidden)} hidden, {len(visible)} preview controls.")
    print("PASS: No overlapping explicit lamp, relay, serial or I2C pin roles on either board.")

if __name__ == "__main__":
    main()

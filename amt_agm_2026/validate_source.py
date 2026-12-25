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

if __name__ == "__main__":
    main()

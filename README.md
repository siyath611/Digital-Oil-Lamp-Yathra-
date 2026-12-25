# Digital Oil Lamp 
<img width="1536" height="1024" alt="34852f91-86ea-4d0a-861e-32cf7b278e46" src="https://github.com/user-attachments/assets/cc50461a-9095-4765-9e06-b993272ad494" />

A smart ceremonial lamp control system built around an ESP32 web interface and an Arduino Mega controller. This project is designed to control 20 lamps using a web page, OLED status display, and serial communication between the ESP32 and Mega.

The repository contains separate source snapshots for two installations. The original Yathra 2026 version controls 20 lamps; the AMT AGM 2026 version has a separate 31-channel mapping and dashboard. Do not mix the firmware or pin mappings between versions.

## Project Overview

This system is intended for a festival or ceremonial lighting setup where each lamp can be toggled individually or as a group through a local web interface. The ESP32 hosts a lightweight web server, while the Arduino Mega manages the actual lamp outputs and timing logic.

### Core components
- ESP32 for Wi-Fi and web interface
- Arduino Mega for lamp control and command processing
- OLED display for system status
- Relay module for master power control
- 20 lamp/button outputs mapped to Mega digital pins
- Serial communication between ESP32 and Mega

## Features
- Control up to 20 lamp channels individually
- Local web dashboard over Wi-Fi
- Serial command support for direct testing
- OLED visual feedback
- Grand finale lighting sequence
- Diagnostic and troubleshooting support
- Works with hardware serial and legacy serial options

## Repository Contents

The original project files are stored in the `yathra_2026/` directory:

- `yathra_2026/esp32 code .txt` — ESP32 firmware for Wi-Fi, web control, and serial output
- `yathra_2026/ardino mega.txt` — Arduino Mega logic for lamp behavior and controller logic
- `yathra_2026/DEEP_VERIFIED_ESP32_MEGA_PIN_CONNECTIVITY.txt` — detailed connection map and hardware troubleshooting guide

The [AMT AGM 2026 source snapshot](amt_agm_2026/README.md) contains the supplied Mega and ESP32 firmware and the standalone dashboard preview. Read its limitations before using it with hardware.

## Hardware Layout (Yathra 2026 only)

The project uses an ESP32 and Arduino Mega together:

- ESP32 Wi-Fi credentials: configure locally using `wifi_config.example.h`; do not commit the filled-in file.
- ESP32 GPIO 21 → OLED SDA
- ESP32 GPIO 22 → OLED SCL
- ESP32 GPIO 19 / GPIO 18 used for serial communication to Mega
- Arduino Mega pin 4 → relay input

## Lamp Mapping (Yathra 2026 only)

The Mega pins are mapped as follows:

| Lamp / Button | Mega Pin |
|---|---:|
| 1 | 53 |
| 2 | 51 |
| 3 | 49 |
| 4 | 47 |
| 5 | 45 |
| 6 | 43 |
| 7 | 41 |
| 8 | 39 |
| 9 | 37 |
| 10 | 35 |
| 11 | 33 |
| 12 | 31 |
| 13 | 52 |
| 14 | 50 |
| 15 | 48 |
| 16 | 46 |
| 17 | 44 |
| 18 | 42 |
| 19 | 40 |
| 20 | 38 |

## System Behavior

The ESP32 acts as a controller interface, sending commands such as:

- `1:ON`
- `1:OFF`
- `ALL:ON`
- `ALL:OFF`
- `TEST`

Those commands are transmitted to the Arduino Mega, which then switches the relevant lamp outputs and manages timing sequences.

The project also includes a ceremony finale flow where all lamps are turned on, briefly darkened, then lit gradually in sequence before final relay activation.

## Getting Started

### 1. Install required tools
- Arduino IDE
- ESP32 board support package
- Required libraries for OLED and display support
- USB drivers for the ESP32 and Mega

### 2. Configure and upload the firmware
- Copy `wifi_config.example.h` as `wifi_config.h` into the local ESP32 sketch directory; enter the network details locally. Keep the populated header out of Git.
- Upload the ESP32 code to the ESP32 board
- Upload the Mega code to the Arduino Mega board

### 3. Connect the hardware
Follow the wiring details in `yathra_2026/DEEP_VERIFIED_ESP32_MEGA_PIN_CONNECTIVITY.txt` before powering the system.

### 4. Power and test
- Ensure common ground between ESP32 and Mega
- Confirm serial communication is wired correctly
- Open the serial monitor for hardware checks
- Connect to the same trusted local Wi-Fi network and open the web interface

## Web Interface

Once the ESP32 is running, it hosts a local web page for lamp control. The interface allows lamp toggling and can be used to send commands to the controller board.

## Troubleshooting

This project includes several diagnostic checks:

- Power-on self-test sequence
- Direct PC serial monitor testing
- Live serial logging between ESP32 and Mega

Common issues to verify:
- Shared ground between ESP32 and Mega
- Correct TX/RX wiring
- Correct serial port configuration
- OLED I2C connection
- Relay control logic

## Safety Notes

- Double-check all power and ground connections before applying power.
- Use proper current limiting and resistors for each lamp output.
- Avoid powering inductive loads directly without suitable relay protection.
- Verify relay module wiring before running the finale sequence.



# Haisito HB6 Smart Charger

- **Homebox Entity ID**: `3d68b848-3ef7-4b9f-ba47-07788360b045`
- **Manufacturer**: Haisito
- **Covered Models**: `HB6`
- **Manual Part Number**: N/A (Multilingual Instruction Manual, 2023)
- **Manual Attachment**: Stored in Homebox entity and locally at `images/processed/Haisito_HB6_Smart_Charger_Manual.pdf`

---

## Specifications

| Spec | Value |
|---|---|
| **Capacity** | Charge Power: Max. 80W (0.1-6.0A); Discharge Power: Max. 10W (0.1-2.0A); Balance Current: Max. 300mA; Input: DC 11-18V; Batteries: LiPo/Li-ion/LiFe 1-6S (LiPo 3.7V/cell, max 4.2V; Li-ion 3.6V/cell, max 4.1V; LiFe 3.3V/cell, max 3.8V; LiHV 3.8V/cell, max 4.35V), NiMH/NiCd 1-15 cells (1.2-18.0V), Pb (Lead Acid) 2-20V / 1-10 cells (up to 12 cells / 24V); Display: 1602 LCD; Controls: 4 buttons (BATT TYPE/STOP, DEC, INC, START/ENTER); 5 data memory slots |
| **Dimensions** | 133 x 87 x 33 mm |
| **Weight** | 277 g |

---

## Part & Accessory Numbers

- DC Input Port (DC 11-18V power supply required; never connect directly to AC power)
- Output Port: 4mm Banana Plug (+/-)
- Balance Lead Sockets: JST-XH Ports (2S-6S)
- Temperature Sensor Port (optional external temperature probe for Temp Cut-Off)
- Charge Modes: Charge, Discharge, Balance Charge, Fast Charge, Storage Charge, NiCd/NiMH Cycle, Data Store/Load (5 profiles)
- User Settings: LiPo/LiIo/LiFe CHK Time (default 10 min); NiMH D.Peak 7mV (5-20mV); NiCd D.Peak 12mV (5-20mV); Waste Time 0-60 min; Safety Timer, Capacity Cut-Off, Input Power Low, Key Beep/Buzzer
- Recommended 1C Charge Current Guide: 250mAh -> 0.25A; 600mAh -> 0.6A; 1100mAh -> 1.1A; 1800mAh -> 1.8A; 2200mAh -> 2.2A; 5000mAh -> 5.0A
- Connection Order: (1) DC power -> (2) Positive/negative output leads -> (3) Battery to charge cable -> (4) Balance port to battery
- Support & Warranty: 1-year warranty (Dongguan Haitan), Tel +86-755-81723747, wgcustomerservice@hotmail.com

---

## Error Codes & Diagnostics

| Code | Meaning | Action |
|---|---|---|
| `REVERSE POLARITY` | Incorrect polarity connected. | Disconnect immediately and reconnect positive (+) and negative (-) leads with correct polarity. |
| `CONNECTION BREAK` | Battery connection is interrupted. | Check main output 4mm banana plugs, charge cable, and battery connector for loose or broken connections. |
| `SHORT ERR` | Short-circuit of the output termination. | Disconnect battery and inspect output leads and connectors for short circuits; never allow positive and negative electrodes to touch. |
| `INPUT VOL ERR` | Input low/allow voltage protection triggered. | Verify DC power supply provides stable DC 11-18V and check Low Input VOLT Cutoff in USER SETTING. |
| `VOL SELECT ERR` | The voltage of the battery pack has been selected incorrectly. | Verify battery chemistry and cell count match the selected program before starting. |
| `BREAK DOWN` | The charger has malfunctioned for some reason. | Stop using the charger and seek professional advice or contact support. |
| `BATTERY CHECK LOW VOLTAGE` | The voltage is lower than what is set. | Check the number of cells in the battery pack and verify the pack is not over-discharged. |
| `BATTERY CHECK HIGH VOLTAGE` | The voltage is higher than what is set. | Check the number of cells in the battery pack and verify the selected program voltage. |
| `BATTERY VOLTAGE CELL LOW VOL` | Voltage of one cell in the battery pack is too low. | Check the voltage of each individual cell using the INC key; do not charge dead or damaged cells. |
| `BATTERY VOLTAGE CELL HIGH VOL` | Voltage of one cell in the battery pack is too high. | Check the voltage of each individual cell using the INC key and inspect or balance-charge the pack. |
| `BATTERY VOL ERR CELL CONNECT` | Wrong connection of the connector detected. | Check JST-XH balance port and balance cable connection for misalignment or loose pins. |
| `CONTROL FAILURE` | The processor cannot control the feeding current. | Stop using the charger and have it repaired or contact warranty support. |

# Klein Tools NCVT-3P Non-Contact Voltage Tester

- **Homebox Entity ID**: `c09b8cef-af4f-4608-8c37-c9c27ff034cb`
- **Manufacturer**: Klein Tools
- **Covered Models**: `NCVT-3P`
- **Manual Part Number**: NCVT-3P WEB MANUAL (4 pages, EN/ES/FR; Intertek ETL 5001748)
- **Manual Attachment**: Stored in Homebox entity and locally at `images/processed/Klein_Tools_NCVT_3P_Non_Contact_Voltage_Tester_Manual.pdf`

---

## Specifications

| Spec | Value |
|---|---|
| **Capacity** | Dual-range AC voltage detection: Mode 1 (70 to 1000V AC, Red Power-On LED), Mode 2 (12 to 1000V AC, Blue Power-On LED); 50 to 500 Hz; independent LED flashlight (20 min auto-off); NCV auto power-off after 4 min inactivity; CAT IV 1000V AC, IP67, 6.6 ft. (2 m) drop protection, Pollution Degree 2; 2x AAA 1.5V alkaline batteries; 14° to 122°F (-10° to 50°C), <95% RH non-condensing, altitude up to 6562 ft. (2000 m); UL 61010-1/61010-2-030, CSA C22.2 No. 61010-1/61010-2-030, EN61010/EN61326 |
| **Dimensions** | 6.0" x 0.96" x 1.16" (152 x 24 x 29 mm) |
| **Weight** | 2.5 oz. (72 g) including batteries |

---

## Part & Accessory Numbers

- 1. NCV Power On/Off Button (short press ON or toggle Mode 1 / Mode 2; press & hold OFF; hold >2s from OFF for Silent Mode)
- 2. Flashlight Power On/Off Button (operates independently of NCVT; 20 min auto-off)
- 3–6. Power On/Mode LEDs (Red = Mode 1, Blue = Mode 2), Voltage Detection LEDs in Tip, Non-Contact Tip, LED Flashlight
- 7–10. Pocket Clip, O-ring Seal (tighten Battery Cap snugly for IP67 seal), Battery Cap, 2x AAA 1.5V Alkaline Batteries (included); no user-serviceable parts
- Customer Service: Klein Tools, Inc., 450 Bond Street, Lincolnshire, IL 60069 | 1-800-553-4676 | customerservice@kleintools.com | www.kleintools.com

---

## Error Codes & Diagnostics

| Code | Meaning | Action |
|---|---|---|
| `Green Tip LED (No Beep)` | Self-test passed; tester powered ON with no AC voltage detected. | Verify operation on a known live circuit before and after each use; do not use unless one Power-On LED and green tip LED illuminate. |
| `Blue Tip LED Blinking + Pulsing Beep` | Mode 2 (Blue Power-On LED) detects 12 to 70V AC. | Treat circuit as live (use caution above 25V AC); switch to Mode 1 when testing expected voltages >70V AC to reduce sensitivity to electrical noise. |
| `Red Tip LED Solid + Continuous Beep` | Mode 1 or Mode 2 detects >70 to 1000V AC. | Hazardous live AC voltage present; avoid contact, never apply to uninsulated hazardous live conductors, and never exceed 1000V AC rating. |
| `Blinking Red Power-On LED (Low Battery)` | Low battery at power-on; flashlight is automatically disabled to preserve voltage detection. | Unscrew battery cap, install 2x fresh AAA 1.5V alkaline batteries with proper polarity, and tighten cap snugly against the O-ring seal to maintain IP67 protection. |
| `Silent Operation` | Voltage detection without audible beeps. | From powered-OFF state, press and hold NCV Power button for >2 seconds to power on in silent mode (repeat each time silent operation is desired). |
| `No Indication / False Negative Risks` | Will not detect DC voltage, shielded wire, or ungrounded operator; may miss voltage through gloves, grounded metal conduit, >0.25" (6 mm) distance, or non-sine-wave / outside 50–500 Hz. | Hold tester body with bare hand while grounded, hold tip steady within 0.25" (6 mm) of source, verify on a known live circuit before and after use, and never assume neutral or ground wires are de-energized. |

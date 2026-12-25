# Roborock Q7 L5

- **Homebox Entity ID**: `9082933d-7229-409b-8bdf-6562cc1a3cda`
- **Manufacturer**: Roborock
- **Covered Models**: `Q7 L5 / RRA0TAC`
- **Manual Part Number**: Roborock Q7 Series User Manual (RRA0TAC, 12 pages EN)
- **Manual Attachment**: Stored in Homebox entity and locally at `images/processed/Roborock_Q7_L5_Manual.pdf`

---

## Specifications

| Spec | Value |
|---|---|
| **Capacity** | 14.4V / 3200mAh (TYP) Li-ion battery, rated input 20VDC 0.8A; Charging Dock SPCDZ03RR (also compatible with AED08HRR), Power Supply BLJ18WD200080P-V/S/B (100-240VAC 50/60Hz 0.8A -> 20VDC 0.8A); LiDAR navigation; Dustbin & Water Tank Combo Unit + Mop Module; 2.4 GHz WiFi only (Roborock app); operating temp 4–40°C (39–104°F); dock clearance >= 0.5 m (1.6 ft) sides / 1.5 m (4.9 ft) front; default DND 22:00–08:00; sleep after 10 min paused, auto shutdown after 12 h sleep; recharge every 3 months in storage |
| **Dimensions** | Not listed in manual |
| **Weight** | Not listed in manual |

---

## Part & Accessory Numbers

- Main Brush & Main Brush Cover (clean every 2 weeks; replace every 6–12 months; air-dry away from direct sunlight)
- Side Brush (clean monthly; replace every 3–6 months; secured by screw)
- Washable Filter & Filter Holder (clean every 2 weeks; replace every 6–12 months; dry >= 24 hours before reinstalling; do not touch surface with hands/brushes)
- Dustbin and Water Tank Combo Unit (cold tap water only; no disinfectant; do not rinse/immerse combo unit; empty water tank after mopping)
- Mop Module: Mop Cloth Mount & Mop Cloth (vacuum 3x before first mop; dampen & wring before use; clean after each use; replace every 3–6 months)
- Charging Dock (SPCDZ03RR / AED08HRR), Moisture-Proof Mat (use on wooden floors), Power Adapter (BLJ18WD200080P-V / -S / -B)
- Sensors & Wheels: LiDAR Sensor, Bumper, Dock Locator, Cliff Sensors, Omnidirectional Wheel, Main Wheels, Charging Contacts (wipe with soft dry cloth; no chemicals)
- Compliance & Info: Beijing Roborock Technology Co., Ltd. (EU Directive 2014/53/EU, radio equipment RRA0TAC) | https://global.roborock.com/pages/compliance

---

## Error Codes & Diagnostics

| Code | Meaning | Action |
|---|---|---|
| `Flashing Red LED (Error)` | Robot error occurred; app shows pop-up notification and voice alert may sound (sleeps after 10 min if unresolved). | Check Roborock app alert, clear obstructions/sensors, or restart robot; note that manually placing a malfunctioning robot on the dock ends the current cleanup. |
| `Power Indicator LED States` | Steady white = ready/cleaning/docking/mapping; Breathing white = starting/charging (>20%); Flashing white slow = waiting WiFi; Flashing white fast = updating/connecting; Steady red = battery <20%; Breathing red = charging (<20%). | Keep robot docked when idle; scheduled cleanings require >20% battery and robot cannot be turned off while charging. |
| `Reset WiFi / Unable to Connect` | WiFi disabled, router/password changed, or poor signal (only 2.4 GHz WiFi is supported). | Turn robot on, press and hold Power/Clean + Dock simultaneously for 3 seconds until 'Entering network configuration mode' plays and LED flashes white slowly, then add in Roborock app. Wait 5 min after reset without connecting to disable WiFi. |
| `Factory Reset / Abnormal Behavior` | Robot unresponsive, cannot turn off, or behaves abnormally. | With robot powered on, press and hold Dock for 5 seconds; after the voice message, press and hold Dock for 5 seconds again to restart and restore factory settings (clears WiFi & schedules). |
| `Low Power Mode` | Reduce standby power consumption while docked. | While docked, press and hold Power/Clean for 10 seconds to activate Low Power mode; press Power/Clean until LED brightens to deactivate. |
| `Unable to Power On or Charge / Slow Charging` | Battery depleted, dock unplugged, dirty contacts, or ambient temperature outside 4–40°C (39–104°F). | Verify both ends of power adapter, wipe dock and robot charging contacts with a soft dry cloth, and operate within 4–40°C (charging slows automatically at high/low temps). |
| `Unable to Return to Dock / Does Not Resume` | Obstacles/direct sunlight blocking dock beacon, robot moved manually (regenerates map), DND mode active (22:00–08:00), or sent to dock manually. | Ensure >= 0.5 m (1.6 ft) side and 1.5 m (4.9 ft) front dock clearance away from direct sunlight; start from dock; disable DND if auto top-up resume is needed. |
| `Noise / Poor Cleaning / Missed Spots / Little Water` | Jammed main/side brush or omnidirectional wheel, full dustbin or clogged filter, dirty cliff sensors, or empty water tank / low app water flow. | Turn off robot and clean brushes/wheels (pry omnidirectional wheel axle with small screwdriver), empty dustbin, rinse & 24h-dry washable filter, wipe cliff sensors dry, refill tank with cold tap water, and raise water flow in app. |

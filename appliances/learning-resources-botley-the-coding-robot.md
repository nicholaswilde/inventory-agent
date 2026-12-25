# Learning Resources Botley the Coding Robot

- **Homebox Entity ID**: `ec9225fc-f84f-46f4-ab47-74de093083ab`
- **Manufacturer**: Learning Resources
- **Covered Models**: `Botley`
- **Manual Part Number**: Botley-Instructions.pdf (STEAM Resource Info. Pages for Kits, 10 pages)
- **Manual Attachment**: Stored in Homebox entity and locally at `images/processed/Learning_Resources_Botley_the_Coding_Robot_Manual.pdf`

---

## Specifications

| Spec | Value |
|---|---|
| **Capacity** | Screen-free coding robot for ages 5+; 2 programming modes: CODE (IR Remote Programmer, up to 80-step sequences, approx. 8" per step forward/reverse, 90° left/right turns, Loop, Object Detection) and LINE FOLLOWING (bottom optical sensor follows 4–10 mm solid black line on white); IR transmit range up to 10 ft in ordinary room lighting; 3 sound settings (High, Low, Off); works best on hard flat surfaces |
| **Dimensions** | Not listed in manual (approx. 8" travel per step) |
| **Weight** | Not listed in manual |

---

## Part & Accessory Numbers

- Botley Robot: bottom 3-position power switch (OFF / CODE / LINE), top center STOP / Start Line-Following button, top step-indicator lights, object-detection eyes, bottom optical line-following sensor
- Remote Programmer (9 buttons): TRANSMIT, FORWARD (~8" / 1 step), REVERSE (1 step), TURN LEFT (90°), TURN RIGHT (90°), OBJECT DETECTION, LOOP, CLEAR, SOUND (High / Low / Off)
- Color-Coordinated Coding Cards (match Remote Programmer button colors; line up horizontally to track steps)
- Double-Sided Line-Following Puzzle Tiles (connect black-line side face-up; custom paths require 4–10 mm solid black marker on white paper)

---

## Error Codes & Diagnostics

| Code | Meaning | Action |
|---|---|---|
| `Negative Sound After TRANSMIT` | Program failed to transmit to Botley (steps remain in Remote Programmer memory until CLEAR is pressed). | Press TRANSMIT again without re-entering steps; verify bottom POWER switch is in CODE position, point Remote Programmer directly at Botley within 10 ft, move closer, and reduce bright ambient light. |
| `Step Limit Sound (80-Step Max)` | Programmed sequence exceeded the 80-step maximum. | Press CLEAR to erase saved steps and shorten the program to <= 80 steps (use LOOP for repeated patterns). |
| `Spins Around in LINE Mode` | Bottom optical sensor is not positioned directly over the black line. | Slide bottom switch to LINE, place sensor directly on the black line, press top center button, and nudge Botley closer until he says 'Ah-ha' upon locking onto the line. |
| `Erratic Path in LINE Mode` | Disconnected puzzle tiles, wrong line width, or dark floor patterns/color changes near the line. | Ensure puzzle tile black lines connect cleanly; for hand-drawn paths use a solid black marker 4–10 mm wide on plain white paper with no nearby dark patterns or color changes. |
| `Adding Steps / Emergency Stop` | Need to append steps to an existing sequence or stop Botley mid-run. | After Botley finishes, enter more steps and press TRANSMIT to replay from start plus new steps (press CLEAR first to start fresh); press top center button anytime to STOP (or pick Botley up in LINE mode). |

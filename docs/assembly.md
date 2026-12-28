# Assembly guide

Twelve steps, one picture each. **Purple** = the printed part you add now. **Grey** = printed parts already in place. **Red arrows** = where things go.

Left, right and front are as you see them when using the deck, with the ports at the front.

> **Leave the battery out and USB unplugged until step 12.**

## What you need

![All printed parts](renders/exploded.png)

- **Printed parts:** everything above, plus the keyboard plate. Files are in [`hardware/print/`](../hardware/print).
- **Rails, one pair:** 0.10 mm gap (`7-left-rail`, `8-right-rail`), 0.05 (`rails-tight`) or 0.00 (`rails-zero-gap`). A smaller gap swings less but may slide more stiffly.
- **Electronics:** Pi Zero 2 W with header, X306, 18650 cell, 3.7" e-paper module, CardKB, Dupont cables.
- **Screws:** six M2 x 8 self-tapping, plus machine screws that fit the X306 standoffs.
- **First:** put the SD card with the [software](../software/README.md) in the Pi. Clean the rail grooves in the base.

---

## 1. Plate onto the X306

![Step 1](assembly/step-01.png)

Use machine screws here, never self-tapping ones.

## 2. Pi onto the X306

![Step 2](assembly/step-02.png)

Turn it over. The header pins point up, beside the battery holder.

## 3. Keyboard onto the plate

![Step 3](assembly/step-03.png)

Turn it back. The keyboard just rests on the plate for now.

## 4. Wiring

![Step 4](assembly/step-04.png)

Connect the keyboard wires in step 6, and the display wires in step 10. The Pi's signal pins only tolerate 3.3 V.

## 5. Into the base

![Step 5](assembly/step-05.png)

Lower it about 1 mm back from the front wall, then slide it forward under the front lip.

## 6. Keyboard clamp

![Step 6](assembly/step-06.png)

Lead the keyboard wires down through the gap on the left and connect them to the Pi. Then tighten the two screws in turns, a little at a time.

**Check:** the keyboard doesn't move, and no wire is pinched.

## 7. Display into the shell

![Step 7](assembly/step-07.png)

Put the shell face down on a soft cloth. The display goes on the four pins first, then the spacers.

## 8. Slide frame onto the shell

![Step 8](assembly/step-08.png)

Pass the display cable through the slot first. The frame stays loose until step 11, so hold the two together.

## 9. Rails onto the base

![Step 9](assembly/step-09.png)

Push both in from the sides, level with each other.

## 10. Screen half onto the rails

![Step 10](assembly/step-10.png)

Lead the display cable down behind the keyboard plate, to the right of the clamp, and connect it to the Pi. Leave enough slack for the screen to slide 53 mm. Then lower the screen half.

## 11. Four screws from the back

![Step 11](assembly/step-11.png)

M2 x 8. Put all four in loosely, then:

1. Tighten 1 and 2 (right rail).
2. Push the left rail snug against the base.
3. Tighten 3 and 4 (left rail).

**Check:** it slides freely, clicks near each end, and the cable doesn't catch.

## 12. Battery

![Step 12](assembly/step-12.png)

Check the wiring once more, power and ground above all. A reversed cell can damage the board. Then press the power button on the right side.

## Done

| Closed | Open |
|---|---|
| ![Closed](renders/closed.png) | ![Open](renders/open.png) |

## If something is wrong

| Problem | Try |
|---|---|
| Slides stiffly | Set the left rail again with less pressure, slide it back and forth to wear it in, or sand the sloped faces lightly |
| Swings when open | Set the left rail again, pushed snug. If that doesn't help, use rails with a smaller gap |
| Keyboard connector hits the shell | The shell is the wrong way round: its notch goes at the front left |
| Shell doesn't close | Check that the spacers sit on their pins and no cable is trapped |

Keep the deck out of hot cars: PLA softens at around 55 to 60 °C.

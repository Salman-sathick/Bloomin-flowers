# Sunflower

An animated sunflower that follows the sun. It opens at sunrise, turns left and right to track the sun across the sky, and closes again at sunset. Everything is drawn with math in Python, with no images and no design tools.

Built by RYU as a vibe-coded project, using Claude to write the code.

# flower

An animated flower . Everything is drawn with math in Python, with no images and no design tools.

Built by RYU as a vibe-coded project, using Claude to write the code.

## Features

- A full day and night cycle with sunrise, noon, sunset, a moon, and stars
- The flower head turns to face the sun as it moves from left to right
- Petals open as the sun climbs and close as it sinks
- At night the flower slowly turns back to face the east, ready for the next sunrise
- A neon-light version (`sunflower_neon.py`) with a glowing synthwave grid floor

## Files

| File | What it is |
|---|---|
| `sunflower.py` | The main sunflower animation |
| `sunflower_neon.py` | The neon-light version |

## How to run it

1. Install [Python](https://www.python.org/downloads/). On Windows, tick **Add Python to PATH** during setup.
2. Install pygame:
   ```
   pip install pygame
   ```
3. Run the animation:
   ```
   python sunflower.py
   ```
   or the neon version:
   ```
   python sunflower_neon.py
   ```

## Controls

| Key | Action |
|---|---|
| Left arrow | Move the sun backward |
| Right arrow | Move the sun forward |
| Space | Speed up time |
| Esc | Quit |

## How it works

- The sun follows a simple arc, and its height decides how open the flower is and how bright the sky looks.
- The flower head is a flat disc that gets narrower as it turns, which gives the feel of a real head turning.
- The seeds in the middle use the golden angle (about 137.5°), the same spiral pattern real sunflowers grow.
- The neon version draws everything as glowing outlines, then blurs a copy of the picture and adds it back on top to create the glow.

## Tech

Python 3 and [pygame](https://www.pygame.org/).

## License

MIT

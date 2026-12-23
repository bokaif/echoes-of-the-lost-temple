<div align="center">
  <img src="assets/icon.png" alt="Echoes of the Lost Temple" width="140" />
  <h1>Echoes of the Lost Temple</h1>
  <p>A 3D action-roguelite built with Python and OpenGL where your past self fights beside you.</p>
  <p>
    <a href="https://github.com/bokaif/echoes-of-the-lost-temple/releases/tag/latest"><strong>Download Latest Release (Windows &amp; Linux)</strong></a>
  </p>
</div>

---

## Overview

**Echoes of the Lost Temple** is a fast-paced isometric 3D action-roguelite originally built as a Computer Graphics coursework project using Python, PyOpenGL, and FreeGLUT.

Explore procedurally generated temple floors inspired by Bangladeshi heritage sites — **Paharpur Bihar**, **Kantanagar Temple**, **Mahasthangarh**, and **Shalban Bihar**. Collect three temple crystals on each floor to unlock the exit portal, fight through guardians, and face **Montu** on every third floor.

## Screenshots

| Title Screen | Echo Clone Combat |
| :---: | :---: |
| ![Title Screen](assets/screenshots/title.png) | ![Echo Clone Combat](assets/screenshots/combat.png) |

| Montu Boss Fight | Floor Upgrades |
| :---: | :---: |
| ![Montu Boss Fight](assets/screenshots/boss.png) | ![Floor Upgrades](assets/screenshots/upgrades.png) |

## Features

- **5-Second Fighting Echo Clones:** Rewind time to spawn a cyan echo clone that replays your last 5 seconds of movement, sword slashes, and boomerang disc throws.
- **Clone Swap & Echo Combos:** Swap positions with your clone for an AoE burst, lure enemies into flanking setups, or land synced player + clone strikes for **2.2× Echo Combo** damage.
- **Melee, Boomerang Disc & Parry:** Chain 3-hit sword combos, bounce throwing discs off temple walls, and slash incoming fireballs to parry them back at enemies (piercing Shield Golem armor).
- **Clone-Only Crystal Vaults:** Use your clone to hold down pressure switches while you grab crystals locked behind sliding stone gates.
- **Guardians & Boss Fight:** Battle Lancers, Shield Golems, sweeping Laser Turrets, and **Montu** (featuring sweeping twin beams, shockwave slams, and Phase 2 shield pillars).
- **Upgrades, Endless Mode & Persistent High Score:** Pick between-floor upgrades (`Strong Sword`, `Clone Bomb`, `Shock Dash`, `Shield`), continue into Endless Mode after Floor 3, and keep your best score saved locally across sessions.
- **Custom Software Depth-Sorted 3D Renderer & Vector UI:** Backface-culled 3D primitives, dynamic lighting glow, custom `GL_QUADS` geometric font, and borderless fullscreen support.

## Controls

| Key / Input | Action |
| :--- | :--- |
| `W` `A` `S` `D` | Move (camera-relative 8-way) |
| `Left Click` | 3-hit sword combo & fireball parry |
| `Right Click` | Throw boomerang disc |
| `Space` | Directional dash (i-frames) |
| `T` | Time rewind & spawn 5-second echo clone |
| `Q` | Swap places with active clone (AoE burst) |
| `C` | Toggle action camera / tactical map overview |
| `Arrow Keys` | Orbit and tilt camera |
| `F11` / `F` | Toggle borderless fullscreen / windowed |
| `Esc` / `P` | Pause / resume |
| `R` | Quick restart |

## Download & Play

Pre-built standalone binaries for **Windows** and **Linux** are automatically published on the [Latest Release](https://github.com/bokaif/echoes-of-the-lost-temple/releases/tag/latest) page:

- **Windows:** Download `echoes-of-the-lost-temple-windows.exe` and double-click to play.
- **Linux:** Download `echoes-of-the-lost-temple-linux`, then run:
  ```bash
  chmod +x echoes-of-the-lost-temple-linux
  ./echoes-of-the-lost-temple-linux
  ```

## Run from Source

Requires **Python 3.10+**.

```bash
git clone https://github.com/bokaif/echoes-of-the-lost-temple.git
cd echoes-of-the-lost-temple
pip install -r requirements.txt
python echoes_of_the_lost_temple.py
```

> **Linux note:** If running from source on Linux, make sure FreeGLUT is installed (`sudo apt install freeglut3-dev` on Debian/Ubuntu, or `freeglut` on Fedora/Arch).

## Credits

Built for our Computer Graphics course by:

- **Badruddoza Kaif** — [@bokaif](https://github.com/bokaif)
- **Auritra Bose** — [@Arbose25](https://github.com/Arbose25)
- **Maksuratun Nessa** — [@nessa-cop](https://github.com/nessa-cop)

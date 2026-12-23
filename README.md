<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg" />
    <img src="assets/banner-dark.svg" alt="Echoes of the Lost Temple" width="520" />
  </picture>
  <p>A 3D action-roguelite built with Python and OpenGL where your past self fights beside you.</p>
  <p>
    <a href="https://github.com/bokaif/echoes-of-the-lost-temple/releases/tag/latest"><strong>Download Latest Release (Windows &amp; Linux)</strong></a>
  </p>
</div>

---

## About

**Echoes of the Lost Temple** is an isometric 3D action-roguelite built in Python with PyOpenGL and FreeGLUT. Everything in the game, from the 3D temple geometry and depth-sorted renderer to the custom vector font and UI, is drawn directly with OpenGL primitives and no external game engine.

Each floor is procedurally generated across four temple themes inspired by Bangladeshi heritage sites: **Paharpur Bihar**, **Kantanagar Temple**, **Mahasthangarh**, and **Shalban Bihar**. Collect three crystals on each floor to unlock the exit portal, fight past temple guardians, and face **Montu** on every third floor.

## Screenshots

| Title Screen | Echo Clone Combat |
| :---: | :---: |
| ![Title Screen](assets/screenshots/title.png) | ![Echo Clone Combat](assets/screenshots/combat.png) |

| Montu Boss Fight | Floor Upgrades |
| :---: | :---: |
| ![Montu Boss Fight](assets/screenshots/boss.png) | ![Floor Upgrades](assets/screenshots/upgrades.png) |

## Features

- **5-Second Echo Clones:** Rewind time to spawn a cyan clone that replays your last 5 seconds of movement, sword slashes, and boomerang disc throws.
- **Clone Swap & Echo Combos:** Swap places with your clone for an AoE burst, lure enemies into flanks, and land synced player + clone hits for **2.2x** damage.
- **Sword Combo, Boomerang Disc & Parry:** Chain 3-hit melee combos, bounce throwing discs off walls, and slash fireballs to deflect them back at enemies.
- **Crystal Vault Puzzles:** Use your clone to hold floor switches while you collect crystals behind sliding stone gates.
- **Guardians & Bosses:** Fight Lancers, Shield Golems, Laser Turrets, and **Montu** (sweeping twin beams, shockwave slams, and Phase 2 shield pillars).
- **Upgrades, Endless Mode & Saves:** Pick upgrades between floors (`Strong Sword`, `Clone Bomb`, `Shock Dash`, `Shield`), continue into Endless Mode after Floor 3, and keep your best score saved across sessions.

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

Standalone builds for **Windows** and **Linux** are available on the [Latest Release](https://github.com/bokaif/echoes-of-the-lost-temple/releases/tag/latest) page:

- **Windows:** Download `echoes-of-the-lost-temple-windows.exe` and double-click to run.
- **Linux:** Download `echoes-of-the-lost-temple-linux` and run:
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

> **Linux note:** If running from source on Linux, install FreeGLUT first (`sudo apt install freeglut3-dev` on Debian/Ubuntu, or `freeglut` on Fedora/Arch).

---

Created for the **CSE 423 (Computer Graphics)** course at **BRAC University** by **Badruddoza Kaif** ([@bokaif](https://github.com/bokaif)), **Auritra Bose** ([@Arbose25](https://github.com/Arbose25)), and **Maksuratun Nessa** ([@nessa-cop](https://github.com/nessa-cop)).

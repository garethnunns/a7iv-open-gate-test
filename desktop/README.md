# Desktop window (Windows, macOS, Linux)

A window for this kit: pick what to apply, tick the options, press **Apply to camera**. It runs the kit's own apply script, unchanged,
with the same arguments as the launcher you picked plus the boxes you ticked. The window shows the command line it will run.

## Start it

1. Run the setup script of your system once, as for the launchers (`windows\setup.cmd`, `macos/setup.command`, `linux/setup.sh`).
2. Start the window:
   - Windows: `windows\open_gate_window.cmd`
   - macOS: `macos/open_gate_window.command`
   - Linux: `linux/open_gate_window.sh` (only in kits that have a `linux` folder)

The window needs tkinter in that Python:
- Windows and macOS: Python from python.org has it. Homebrew's Python leaves it out: `macos/setup.command` installs it for you
  (`brew install python-tk@<your Python's version>`), or run that yourself and start the window again.
- Linux: the distribution's package (Debian/Ubuntu `python3-tk`, Fedora `python3-tkinter`, Arch `tk`).

## What it does

- **Apply to camera** asks you to confirm, then runs the apply. The script's own questions come up as dialogs:
  - the firmware version, unless you typed it in the window;
  - YES, unless you ticked "Skip typing YES (-y)": then the Apply popup is the only confirmation;
  - NTSC or PAL, where you left that on "ask".
  An empty answer makes the script stop with nothing sent.
- **Self-test** and **Dry run** run the script's own offline checks on its simulated camera. Nothing is sent to any device.
- **Stop waiting** is Ctrl+C for the script. Use it while it waits for the camera, when nothing has been sent yet. During a step, let
  it finish.
- **Sessions folder** opens the folder where the apply saves its sessions.
- **The left pane**: open-gate states and single mods are grouped, with the picked one's description under it. The put-backs are folded away under "Show put-backs", because a
  cold boot removes the other mods anyway. Noise reduction off is the exception: the camera saves it (reported in kit 2.4), so it needs
  "Put back noise reduction" and then the saving sequence; the Apply popup says so whenever a run switches noise reduction off. The recording settings are drop-downs. An add-on's description shows when you hover over it or
  tick it. **EXPERIMENTAL** marks every mod whose own description says it has not run on this camera yet, and the Apply popup lists
  the experimental ones you picked.
- Hover over a button for what it does.
- **Firmware version** (under Camera and confirmation): type the version the camera shows (Menu > Setup > Version) and the window passes it as
  `--firmware`, so the script does not ask. Leave it empty to be asked at each run. Either way the script refuses any version other
  than the one the kit is for.

What the window offers is listed in `desktop/kit_options.json`, which the kit's publish script writes from the launcher list.

### Saved settings

The window remembers what you picked (what to apply, the choices, the boxes, extra options, the firmware version and the Keychain box)
and restores it at the next start. The file is per user and outside the kit folder, so a new kit version keeps it:

- macOS: `~/Library/Application Support/Open Gate/<kit>/settings.json`
- Windows: `%APPDATA%\Open Gate\<kit>\settings.json`
- Linux: `~/.config/open-gate/<kit>/settings.json` (or under `$XDG_CONFIG_HOME`)

Picks are saved by name. An option a newer kit no longer has comes back as its default, and so does everything when the file is
damaged. Delete the file to start from the defaults. The password is never in this file.

### The password (macOS and Linux)

On macOS and Linux a live run needs admin rights, because the system's own USB driver holds the camera. The window starts only the
apply through `sudo`, as the `.command` and `.sh` launchers do. The window itself never runs as root. Afterwards the sessions are
given back to your user.

- The first live apply asks for your password. Once `sudo` has accepted it, the window keeps it in memory and does not ask again until
  you close the window.
- macOS: **Remember my password in the login Keychain** (off by default) also saves it in your login Keychain, so the window never
  asks. It is saved only after `sudo` accepts it. It is removed when `sudo` refuses it, for example after you change your Mac
  password, and when you untick the box.
- When `sudo` refuses the password, nothing is sent, the kept copy is forgotten, and the next apply asks again.

## A packaged app (optional)

`desktop/build_package.py` makes an app with PyInstaller. It must run on the system the app is for:

```
windows\.venv\Scripts\python.exe -m pip install -r desktop\requirements-build.txt
windows\.venv\Scripts\python.exe desktop\build_package.py
```

On macOS use `macos/.venv/bin/python`, on Linux `linux/.venv/bin/python`. The app lands in `desktop/dist`. Keep it inside the kit's
folder: it reads `kit_options.json` and the kit's scripts from there. The macOS app is unsigned, so right-click it and choose Open the
first time.

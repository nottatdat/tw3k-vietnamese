# Playsets for the Total War: THREE KINGDOMS launcher

The stock launcher has a single mod list. Switching between overhaul campaigns means ticking and dragging
dozens of mods every time. This patch adds **playsets** to the launcher's mod manager, similar to the
Paradox launcher's:

- **Picker in the header.** Choose a playset and the launcher's list becomes exactly that playset: those
  mods active, in its order, and every other mod inactive below them.
- **It follows your edits.** Tick, untick or drag mods in the launcher's own list and the active playset is
  updated as you go. There is no Save button.
- **Manager window.** Create empty playsets, and duplicate, rename or delete them. Reorder mods by dragging
  or with the arrows, add any installed mod, remove mods, or activate a playset.
- **Sharing.** Export a playset to a file or copy it to the clipboard; import files or paste. A shared
  playset carries each mod's Workshop id. Mods you don't have are listed as *Not installed*, with a button
  that opens their Workshop page in Steam.

It only changes the launcher's own files. The game, your mods and the stock mod list file format are untouched.

## Install

Needs Python 3 (on Windows: [python.org](https://www.python.org/downloads/) or the Microsoft Store).
Close the launcher, then run from this folder:

```
python install.py
```

The script finds the game through Steam, including other Steam library folders. If it can't, pass the game
folder (the one that contains `launcher` and `data`):

```
python install.py --game-dir "D:\SteamLibrary\steamapps\common\Total War THREE KINGDOMS"
```

Open the launcher and go to the mod manager. The picker sits left of *Filter by*.

- A game update can replace the launcher. If the picker is gone, run `install.py` again.
- `python install.py --remove` puts the original launcher back. A copy of the original is kept as
  `launcher/resources/app.asar.stock`.
- Linux (Proton) works the same. The script looks in `~/.steam/steam`, `~/.local/share/Steam` and the
  Flatpak Steam folder.

## Using it

- **First start.** Your current mod list becomes a playset named *Default*. Create more with
  *+ New playset…* in the picker, or with *New* / *Duplicate* in *Manage*.
- **Load order.** The top of a playset loads first and wins over the mods below it, the same as the
  launcher's own list.
- **Switching.** The launcher reloads its page, then reopens the mod manager. If you edited the active
  playset in *Manage*, the change is applied when you close the window.
- **Missing mods.** A playset can hold mods you haven't installed, for example after importing someone
  else's. They stay in the playset and keep their place. The header shows how many are missing; subscribe
  in Steam, then switch to the playset again.

Playsets are stored in `%APPDATA%\The Creative Assembly\Launcher\playsets.json` (under Proton:
`steamapps/compatdata/779340/pfx/drive_c/users/steamuser/AppData/Roaming/...`). The file is plain JSON:

```json
{
  "version": 2,
  "game": "threekingdoms",
  "active": "My campaign",
  "playsets": [
    { "name": "My campaign",
      "mods": [ { "pack": "my_translation.pack", "workshop": "123456789", "title": "My translation" },
                { "pack": "!big_overhaul.pack", "workshop": "987654321" } ] }
  ]
}
```

`pack` is the pack file name in lower case. `workshop` and `title` are optional. Exported files have the
same shape, with `"format": "tw3k-playsets"` and no `active`. Version-1 files (a list of pack names per
playset) are upgraded on first start, and the old file is kept as `playsets.json.v1-backup`.

## Example

`examples/vietnamese.playsets.json` holds the playsets for the Vietnamese translations in this repository
(307 BC, 384 4.0, Ming 1644, 1127, 1360, 190 Expanded, 1004–1449). Import it with *Manage → Import…*.
Subscribing to the matching Workshop collections installs everything they need.

## How it works

The launcher is an Electron app (`launcher/resources/app.asar`). `install.py` unpacks it, adds `playsets.js`
to `index.html` ahead of the launcher's own code, and adds one assignment to the launcher's mod data service
(`window.__twModdata = this`). That way the script can see the list you are editing before the launcher saves
it. It then repacks the archive. `tools/asar.py` repacks in the original order, so an unchanged archive comes
back byte for byte.

A switch rewrites `20190104-moddata.dat` (the launcher's mod list), and the page is reloaded. The launcher
blocks normal navigation, so the reload goes through Electron's `webContents`. The playset is applied again
at startup, before the launcher reads the file. That way a list saved on the way out can't undo the switch.
The previous mod list is kept as `20190104-moddata.dat.before-playset`.

`python install.py --devtools-port 9229` also opens Chrome DevTools on that port for development. Messages
from the script start with `[playsets]` and also end up in the launcher's `launcher.log`.

Tested with launcher 3.25.3 (Electron 2), on Linux through Proton.

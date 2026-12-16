#!/usr/bin/env python3
"""Add playsets to the Total War: THREE KINGDOMS launcher (Windows and Linux/Proton).

  python install.py                     find the game through Steam and patch its launcher
  python install.py --game-dir DIR      the game folder (the one with launcher/ and data/ in it)
  python install.py --remove            put the original launcher back
  python install.py --devtools-port N  also open Chrome DevTools on port N (for development)

Close the launcher first. Run it again after a game update replaces the launcher.
The original launcher is kept next to it as launcher/resources/app.asar.stock.
"""
import argparse, os, re, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import asar  # noqa: E402

GAME_FOLDER = 'Total War THREE KINGDOMS'
MARK = 'playsets.js'
SCRIPT_TAG = '<script type="text/javascript" src="main.bundle.js"></script>'
# expose the launcher's mod data service (Angular, in main.bundle.js) as window.__twModdata
HOOK_OLD = 'this.analytics=o,this.loaded=!1}get data(){'
HOOK_NEW = 'this.analytics=o,this.loaded=!1,window.__twModdata=this}get data(){'
DEVTOOLS_OLD = "var electron_1 = require(\"electron\");"


def steam_roots():
    roots = []
    if os.name == 'nt':
        try:
            import winreg
            for hive, key in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam'),
                              (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam')):
                try:
                    with winreg.OpenKey(hive, key) as k:
                        for name in ('SteamPath', 'InstallPath'):
                            try: roots.append(winreg.QueryValueEx(k, name)[0])
                            except OSError: pass
                except OSError: pass
        except ImportError: pass
        roots += [r'C:\Program Files (x86)\Steam', r'C:\Program Files\Steam']
    else:
        h = os.path.expanduser('~')
        roots += [h + '/.steam/steam', h + '/.local/share/Steam', h + '/.var/app/com.valvesoftware.Steam/.local/share/Steam',
                  h + '/Library/Application Support/Steam']
    return [r for r in roots if os.path.isdir(r)]


def find_game():
    libs = []
    for root in steam_roots():
        libs.append(root)
        vdf = os.path.join(root, 'steamapps', 'libraryfolders.vdf')
        try: text = open(vdf, encoding='utf-8', errors='replace').read()
        except OSError: continue
        libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s*"([^"]+)"', text)]
    seen = set()
    for lib in libs:
        g = os.path.join(lib, 'steamapps', 'common', GAME_FOLDER)
        key = os.path.normcase(os.path.realpath(g))
        if key in seen: continue
        seen.add(key)
        if os.path.isfile(os.path.join(g, 'launcher', 'resources', 'app.asar')): return g
    return None


def launcher_running():
    try:
        if os.name == 'nt':
            import subprocess
            out = subprocess.run(['tasklist'], capture_output=True, text=True).stdout.lower()
            return 'launcher.exe' in out
        for pid in os.listdir('/proc'):
            if pid.isdigit():
                try: cmd = open('/proc/%s/cmdline' % pid, 'rb').read().lower()
                except OSError: continue
                if b'three kingdoms' in cmd and b'launcher.exe' in cmd: return True
    except Exception: pass
    return False


def replace(src, dst):
    tmp = dst + '.new'
    shutil.copyfile(src, tmp)
    os.replace(tmp, dst)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game-dir'); ap.add_argument('--remove', action='store_true')
    ap.add_argument('--devtools-port', type=int)
    a = ap.parse_args()
    game = a.game_dir or find_game()
    if not game: sys.exit('Could not find %s through Steam; pass --game-dir "<game folder>".' % GAME_FOLDER)
    res = os.path.join(game, 'launcher', 'resources')
    cur, stock = os.path.join(res, 'app.asar'), os.path.join(res, 'app.asar.stock')
    if not os.path.isfile(cur): sys.exit('No launcher found at ' + cur)
    if launcher_running(): print('Note: the launcher is open; close and reopen it to see the change.')

    if a.remove:
        if not os.path.isfile(stock): sys.exit('No saved original launcher (app.asar.stock); nothing to restore.')
        replace(stock, cur); print('Original launcher restored.'); return

    with tempfile.TemporaryDirectory() as w:
        x = os.path.join(w, 'x')
        asar.extract(cur, x)
        if MARK in open(os.path.join(x, 'index.html'), encoding='utf-8').read():
            if not os.path.isfile(stock): sys.exit('The launcher is already patched but app.asar.stock is missing.')
            shutil.rmtree(x); asar.extract(stock, x)
        else:
            shutil.copyfile(cur, stock)  # unpatched: this is the original (possibly updated by Steam)

        p = os.path.join(x, 'index.html'); s = open(p, encoding='utf-8').read()
        if s.count(SCRIPT_TAG) != 1: sys.exit('Unexpected launcher version: main.bundle.js script tag not found.')
        open(p, 'w', encoding='utf-8').write(s.replace(SCRIPT_TAG, '<script type="text/javascript" src="playsets.js"></script>' + SCRIPT_TAG))

        p = os.path.join(x, 'main.bundle.js'); s = open(p, encoding='utf-8').read()
        if s.count(HOOK_OLD) == 1:
            open(p, 'w', encoding='utf-8').write(s.replace(HOOK_OLD, HOOK_NEW))
        else:
            print('Warning: launcher code changed; edits in the launcher list are saved to the playset only when you leave the mod manager.')

        if a.devtools_port:
            p = os.path.join(x, 'main.js'); s = open(p, encoding='utf-8').read()
            if s.count(DEVTOOLS_OLD) != 1: sys.exit('main.js: electron require not found')
            open(p, 'w', encoding='utf-8').write(s.replace(DEVTOOLS_OLD, DEVTOOLS_OLD +
                "\nelectron_1.app.commandLine.appendSwitch('remote-debugging-port', '%d');" % a.devtools_port))

        shutil.copyfile(os.path.join(HERE, 'playsets.js'), os.path.join(x, 'playsets.js'))
        out = os.path.join(w, 'app.asar')
        asar.pack(stock, x, out)
        replace(out, cur)
    print('Launcher patched: ' + cur)
    print('Open the mod manager; the playset picker is in its header.')


if __name__ == '__main__':
    main()

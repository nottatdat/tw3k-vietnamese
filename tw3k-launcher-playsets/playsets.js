/* Playsets for the Total War: THREE KINGDOMS launcher.
 *
 * A playset is a named, ordered list of mods, like the playsets of the Paradox launcher:
 *  - the picker in the mod manager header switches the active playset (the launcher's mod list is rewritten
 *    to exactly that playset, in its order);
 *  - ticking, unticking or dragging mods in the launcher's own list updates the active playset as you go;
 *  - "Manage" opens an editor: create, duplicate, rename, delete, reorder, add and remove mods, and share
 *    playsets as files or through the clipboard. Mods a playset needs but that are not installed are listed
 *    with a link to their Workshop page.
 *
 * Data: <AppData>\The Creative Assembly\Launcher\playsets.json
 *   { "version": 2, "game": "threekingdoms", "active": "<name>",
 *     "playsets": [ { "name": "...", "mods": [ { "pack": "file.pack", "workshop": "123", "title": "..." } ] } ] }
 * "pack" is the lowercase pack file name (the launcher's mod uuid), top of the load order first;
 * "workshop" and "title" are optional and let others find a mod they do not have.
 *
 * Loaded from index.html BEFORE main.bundle.js, so a pending switch is applied before Angular reads the
 * mod list. install.py also exposes the launcher's mod data service as window.__twModdata so the in-memory
 * list (which the launcher only writes to disk when you leave the mod manager or press Play) can be followed live.
 */
(function () {
  'use strict';
  var fs, path, electron;
  try { fs = require('fs'); path = require('path'); electron = require('electron'); }
  catch (e) { console.error('[playsets] node integration missing', e); return; }

  var GAME = 'threekingdoms', APPID = '779340';
  var PENDING = 'tw-playset-pending', REOPEN = 'tw-playset-reopen';
  var FORMAT = 'tw3k-playsets';

  function launcherDir() {
    var appdata = process.env.APPDATA;
    if (!appdata) { try { appdata = electron.remote.app.getPath('appData'); } catch (e) {} }
    return path.join(appdata, 'The Creative Assembly', 'Launcher');
  }
  var DIR = launcherDir();
  var MODDATA = path.join(DIR, '20190104-moddata.dat');
  var SETS = path.join(DIR, 'playsets.json');

  function log() { var a = ['[playsets]'].concat([].slice.call(arguments)); console.log.apply(console, a); }
  function readJSON(p) { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { return null; } }
  function writeAtomic(p, text) { fs.writeFileSync(p + '.tmp', text); fs.renameSync(p + '.tmp', p); }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  // ---------------------------------------------------------------- launcher mod data
  function service() {
    var s = window.__twModdata;
    return s && s.loaded && Array.isArray(s.data) ? s : null;
  }
  function readModdata() { var d = readJSON(MODDATA); return Array.isArray(d) ? d : null; }
  function liveData() { var s = service(); return s ? s.data : (readModdata() || []); }
  function ofGame(data) { return data.filter(function (m) { return m.game === GAME; }); }
  function byUuid(data) { var o = {}; ofGame(data).forEach(function (m) { o[m.uuid] = m; }); return o; }
  function activeUuids(data) {
    return ofGame(data).filter(function (m) { return m.active; })
      .sort(function (a, b) { return a.order - b.order; }).map(function (m) { return m.uuid; });
  }
  function workshopId(m) {
    var r = /\/workshop\/content\/\d+\/(\d+)\//i.exec((m && m.packfile || '').replace(/\\/g, '/'));
    return r ? r[1] : undefined;
  }
  function describe(m) {
    var d = { pack: m.uuid }, w = workshopId(m);
    if (w) d.workshop = w;
    if (m.name && m.name.toLowerCase() !== m.uuid) d.title = m.name;
    return d;
  }
  function title(mod, entry) { return (entry && entry.name) || mod.title || mod.pack; }

  // ---------------------------------------------------------------- playsets.json
  function normMod(x) {
    if (typeof x === 'string') return { pack: x.toLowerCase() };
    if (!x || !(x.pack || x.uuid)) return null;
    var m = { pack: String(x.pack || x.uuid).toLowerCase() };
    if (x.workshop) m.workshop = String(x.workshop);
    if (x.title) m.title = String(x.title);
    return m;
  }
  function normSet(p) {
    var mods = (p.mods || []).map(normMod).filter(Boolean), seen = {};
    mods = mods.filter(function (m) { if (seen[m.pack]) return false; seen[m.pack] = 1; return true; });
    return { name: String(p.name || 'Playset').trim() || 'Playset', mods: mods };
  }
  function uniqueName(store, base, except) {
    var n = base, i = 2;
    while (store.playsets.some(function (p) { return p.name === n && p !== except; })) n = base + ' (' + (i++) + ')';
    return n;
  }
  function findSet(store, name) { return store.playsets.filter(function (p) { return p.name === name; })[0]; }
  function sameList(a, b) { return a.length === b.length && a.every(function (x, i) { return x === b[i]; }); }
  function packs(set) { return set.mods.map(function (m) { return m.pack; }); }
  function installedPacks(set, ids) { return packs(set).filter(function (u) { return ids[u]; }); }

  function saveStore(s) { writeAtomic(SETS, JSON.stringify(s, null, 2)); }
  function loadStore() {
    var raw = readJSON(SETS), data = readModdata() || [], ids = byUuid(data), act = activeUuids(data);
    var s;
    if (raw && Array.isArray(raw.playsets)) {
      s = { version: 2, game: GAME, active: raw.active, playsets: raw.playsets.map(normSet) };
      if (raw.version !== 2) {
        try { fs.writeFileSync(SETS + '.v1-backup', JSON.stringify(raw, null, 2)); } catch (e) {}
        s.playsets.forEach(function (p) { p.mods = p.mods.map(function (m) { return ids[m.pack] ? Object.assign(describe(ids[m.pack]), m) : m; }); });
        log('migrated playsets.json to version 2');
      }
    } else {
      s = { version: 2, game: GAME, playsets: [] };
    }
    if (!findSet(s, s.active)) {
      // pick the playset that matches the current mod list, else keep the current list as a new playset
      var hit = s.playsets.filter(function (p) { return sameList(installedPacks(p, ids), act); })[0];
      if (!hit) { hit = { name: uniqueName(s, s.playsets.length ? 'Current mods' : 'Default'), mods: act.map(function (u) { return describe(ids[u]); }) }; s.playsets.push(hit); }
      s.active = hit.name;
    }
    if (!raw || raw.version !== 2 || raw.active !== s.active) saveStore(s);
    return s;
  }

  // ---------------------------------------------------------------- apply a playset to the launcher list
  function workshopRoot(mods) {
    for (var i = 0; i < mods.length; i++) {
      var p = (mods[i].packfile || '').replace(/\\/g, '/'), k = p.toLowerCase().indexOf('/steamapps/');
      if (k >= 0) return p.slice(0, k) + '/steamapps/workshop/content/' + APPID + '/';
    }
    return null;
  }
  // A mod subscribed since the launcher last saved its list is not in the file yet: find its pack on disk.
  function findWorkshopPack(mod, mine) {
    var root = workshopRoot(mine); if (!root) return null;
    var dirs = mod.workshop ? [mod.workshop] : (function () { try { return fs.readdirSync(root); } catch (e) { return []; } })();
    for (var d = 0; d < dirs.length; d++) {
      var files; try { files = fs.readdirSync(root + dirs[d]); } catch (e) { continue; }
      for (var f = 0; f < files.length; f++) {
        if (files[f].toLowerCase() !== mod.pack) continue;
        var max = mine.reduce(function (a, m) { return Math.max(a, m.order || 0); }, 0);
        return { uuid: mod.pack, order: max + 1, active: false, game: GAME, packfile: root + dirs[d] + '/' + files[f],
                 name: mod.title || files[f], short: '', category: 'campaign', owned: false };
      }
    }
    return null;
  }
  // Rewrite moddata.dat: the playset's installed mods active and on top in its order, everything else inactive below.
  function applyToFile(set) {
    var data = readModdata();
    if (!data) return { missing: set.mods.slice() };
    var mine = ofGame(data), ids = {};
    mine.forEach(function (m) { ids[m.uuid] = m; });
    set.mods.forEach(function (mod) {
      if (ids[mod.pack]) return;
      var m = findWorkshopPack(mod, mine);
      if (m) { data.push(m); mine.push(m); ids[m.uuid] = m; log('registered', m.packfile); }
    });
    var want = packs(set).filter(function (u) { return ids[u]; });
    var rest = mine.filter(function (m) { return want.indexOf(m.uuid) < 0; }).sort(function (a, b) { return a.order - b.order; });
    want.map(function (u) { return ids[u]; }).concat(rest).forEach(function (m, i) { m.order = i + 1; m.active = i < want.length; });
    fs.writeFileSync(MODDATA + '.before-playset', fs.readFileSync(MODDATA));
    writeAtomic(MODDATA, JSON.stringify(data));
    localStorage.setItem('mod-reordered.' + GAME, 'TRUE');
    return { missing: set.mods.filter(function (m) { return !ids[m.pack]; }) };
  }
  // location.reload() is swallowed by the launcher's will-navigate guard; a webContents reload is not.
  function reloadPage() {
    try { electron.remote.getCurrentWebContents().reloadIgnoringCache(); }
    catch (e) { console.error('[playsets] reload failed', e); location.reload(); }
  }
  function activate(name) {
    syncActive();
    var s = loadStore(), set = findSet(s, name);
    if (!set) return;
    s.active = name; saveStore(s);
    var r = applyToFile(set);
    var svc = service(); if (svc) { var d = readModdata(); if (d) svc.data = d; }  // so a save before the reload writes the new list
    localStorage.setItem(PENDING, name);  // re-applied at startup, before Angular reads the file
    localStorage.setItem(REOPEN, '1');    // the reload lands on the game page: go back to the mod manager
    log('switching to', name, r.missing.length ? '(missing ' + packs({ mods: r.missing }).join(', ') + ')' : '');
    reloadPage();
  }

  // startup: finish a switch requested before the reload
  (function () {
    var pending = localStorage.getItem(PENDING);
    if (!pending) return;
    localStorage.removeItem(PENDING);
    try {
      var set = findSet(loadStore(), pending);
      if (set) { applyToFile(set); log('applied at startup:', pending); }
    } catch (e) { console.error('[playsets]', e); }
  })();

  // ---------------------------------------------------------------- follow edits made in the launcher list
  // The launcher list only holds installed mods. Mods of the playset that are not installed keep their place.
  function mergeActive(oldMods, act, ids) {
    var info = {}; oldMods.forEach(function (m) { info[m.pack] = m; });
    var out = act.map(function (u) { var d = describe(ids[u]); return Object.assign({}, info[u] || {}, d); });
    var prev = null;
    oldMods.forEach(function (m) {
      if (ids[m.pack]) { if (act.indexOf(m.pack) >= 0) prev = m.pack; return; }
      var at = prev === null ? 0 : out.map(function (x) { return x.pack; }).indexOf(prev) + 1;
      out.splice(at, 0, m); prev = m.pack;
    });
    return out;
  }
  // Only changes after the mod manager first showed its list are user edits; the first list seen is the baseline
  // (it may differ from the playset if the launcher itself turned a mod off, which must not rewrite the playset).
  var baseline = null;
  function syncActive() {
    if (localStorage.getItem(PENDING)) return;
    var svc = service();
    if (!svc || !document.querySelector('app-mod-manager')) { baseline = null; return; }
    var data = svc.data, act = activeUuids(data);
    if (baseline === null) { baseline = act; return; }
    if (sameList(baseline, act)) return;
    baseline = act;
    var s = loadStore(), set = findSet(s, s.active); if (!set) return;
    var merged = mergeActive(set.mods, act, byUuid(data));
    if (JSON.stringify(merged) === JSON.stringify(set.mods)) return;
    set.mods = merged; saveStore(s);
    log('updated playset', set.name, 'from the launcher list');
  }

  // ---------------------------------------------------------------- sharing
  function exportText(sets) { return JSON.stringify({ format: FORMAT, version: 2, game: GAME, playsets: clone(sets) }, null, 2); }
  function parseImport(text) {
    var o = JSON.parse(text), list;
    if (Array.isArray(o)) list = o;
    else if (o && Array.isArray(o.playsets)) list = o.playsets;
    else if (o && Array.isArray(o.mods)) list = [o];
    else throw new Error('no playsets in this file');
    if (o && o.game && o.game !== GAME) throw new Error('these playsets are for ' + o.game);
    return list.map(normSet);
  }

  // ---------------------------------------------------------------- UI helpers
  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) { if (k === 'on') continue; e.setAttribute(k, attrs[k]); }
    if (attrs && attrs.on) for (var ev in attrs.on) e.addEventListener(ev, attrs.on[ev]);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function btn(label, fn, cls, tip) { return el('button', { type: 'button', 'class': cls || '', title: tip || '', on: { click: fn } }, label); }
  function openWorkshop(id) { try { electron.shell.openExternal('steam://url/CommunityFilePage/' + id); } catch (e) { console.error(e); } }

  var CSS = [
    '.pls-bar{display:flex;align-items:center;margin-right:18px;color:#ddd;font-size:14px}',
    '.pls-bar svg{width:22px;height:22px;fill:#ddd;margin-right:6px}',
    '.pls-bar .lbl{margin-right:8px;text-transform:uppercase;letter-spacing:.5px}',
    '.pls-bar select,.pls-dlg select,.pls-dlg input{background:#1d1d1d;color:#eee;border:1px solid #555;border-radius:2px;height:32px;padding:0 6px;font-size:14px}',
    '.pls-bar select{min-width:150px;max-width:260px}',
    '.pls-bar button,.pls-dlg button{background:#3a3a3a;color:#eee;border:1px solid #666;border-radius:2px;height:32px;margin-left:6px;padding:0 12px;cursor:pointer;font-size:13px}',
    '.pls-bar button:hover,.pls-dlg button:hover{background:#555}.pls-dlg button:disabled{opacity:.4;cursor:default}',
    '.pls-bar .warn{color:#e8b04a;margin-left:10px;font-size:12px;cursor:pointer;text-decoration:underline}',
    '.pls-veil{position:fixed;left:0;top:0;right:0;bottom:0;background:rgba(0,0,0,.65);z-index:10000;display:flex;align-items:center;justify-content:center}',
    '.pls-dlg{width:1040px;max-width:96vw;height:640px;max-height:92vh;background:#202020;border:1px solid #555;box-shadow:0 8px 40px #000;color:#ddd;font-size:14px;display:flex;flex-direction:column}',
    '.pls-dlg h2{margin:0;padding:14px 18px;font-size:18px;font-weight:normal;letter-spacing:.5px;text-transform:uppercase;border-bottom:1px solid #444;display:flex;align-items:center}',
    '.pls-dlg h2 .sp{flex:1}',
    '.pls-body{flex:1;display:flex;min-height:0}',
    '.pls-left{width:300px;border-right:1px solid #444;display:flex;flex-direction:column}',
    '.pls-list{flex:1;overflow-y:auto}',
    '.pls-item{padding:9px 14px;cursor:pointer;border-bottom:1px solid #2d2d2d}',
    '.pls-item:hover{background:#2a2a2a}.pls-item.sel{background:#3b3226}',
    '.pls-item .n{font-size:15px;color:#eee}.pls-item .m{font-size:12px;color:#999;margin-top:2px}',
    '.pls-tag{font-size:11px;background:#7a5a1c;color:#fff;border-radius:2px;padding:1px 5px;margin-left:6px;vertical-align:1px}',
    '.pls-tools{padding:8px;border-top:1px solid #444;display:flex;flex-wrap:wrap;gap:6px}',
    '.pls-tools button{margin:0;flex:1 1 40%}',
    '.pls-right{flex:1;display:flex;flex-direction:column;min-width:0}',
    '.pls-head{padding:10px 14px;border-bottom:1px solid #444;display:flex;align-items:center;min-height:52px}',
    '.pls-head .t{flex:1;font-size:16px;color:#eee;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.pls-mods{flex:1;overflow-y:auto}',
    '.pls-mod{display:flex;align-items:center;padding:5px 10px 5px 14px;border-bottom:1px solid #2a2a2a}',
    '.pls-mod:hover{background:#262626}',
    '.pls-mod .i{width:28px;color:#888;font-size:12px}',
    '.pls-mod .x{flex:1;min-width:0}',
    '.pls-mod .x div{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.pls-mod .p{font-size:11px;color:#888}',
    '.pls-mod .miss{color:#e8b04a;font-size:12px;margin-left:8px;white-space:nowrap}',
    '.pls-mod button{height:26px;padding:0 8px;margin-left:4px}',
    '.pls-mod.drag{opacity:.4}.pls-mod.over{box-shadow:inset 0 2px 0 #d9a440}',
    '.pls-add{padding:8px 14px;border-top:1px solid #444;display:flex;align-items:center}',
    '.pls-add select{flex:1;min-width:0}',
    '.pls-ask{padding:8px;border-top:1px solid #444;display:flex;align-items:center}',
    '.pls-ask input{flex:1;min-width:0}',
    '.pls-note{padding:8px 14px;color:#aaa;font-size:12px;border-top:1px solid #444}',
    '.pls-empty{padding:30px;color:#888;text-align:center}',
    '.pls-err{color:#f07a6a}'
  ].join('');

  // ---------------------------------------------------------------- header bar
  function buildBar() {
    var bar = el('div', { 'class': 'pls-bar', id: 'pls-bar' });
    bar.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 6H2v14c0 1.1.9 2 2 2h14v-2H4V6zm16-4H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-1 9H9V9h10v2zm-4 4H9v-2h6v2zm4-8H9V5h10v2z"/></svg>';
    bar.appendChild(el('span', { 'class': 'lbl' }, 'Playset'));
    var sel = el('select', { title: 'Switch playset' });
    var warn = el('span', { 'class': 'warn', title: 'Open the playset manager' });
    bar.appendChild(sel);
    bar.appendChild(btn('Manage', function () { openManager(); }, '', 'Create, edit and share playsets'));
    bar.appendChild(warn);
    warn.addEventListener('click', function () { openManager(); });
    sel.addEventListener('change', function () {
      var v = sel.value;
      if (v === '\u0000new') { fill(); openManager({ create: true }); return; }
      if (v) activate(v);
    });
    function fill() {
      var s = loadStore();
      sel.innerHTML = '';
      s.playsets.forEach(function (p) { var o = el('option', { value: p.name }, p.name); if (p.name === s.active) o.selected = true; sel.appendChild(o); });
      sel.appendChild(el('option', { value: '\u0000new' }, '+ New playset…'));
      var ids = byUuid(liveData()), set = findSet(s, s.active);
      var miss = set ? set.mods.filter(function (m) { return !ids[m.pack]; }) : [];
      warn.textContent = miss.length ? miss.length + ' mod' + (miss.length > 1 ? 's' : '') + ' not installed' : '';
    }
    fill();
    bar._fill = fill;
    return bar;
  }

  // ---------------------------------------------------------------- manager dialog
  function openManager(opts) {
    opts = opts || {};
    if (document.querySelector('.pls-veil')) return;
    syncActive();
    var store = loadStore(), startActive = JSON.stringify(findSet(store, store.active) || null);
    var selName = store.active, dragFrom = -1, scrolled = false;

    var veil = el('div', { 'class': 'pls-veil' });
    var dlg = el('div', { 'class': 'pls-dlg' });
    veil.appendChild(dlg);
    var h2 = el('h2'); h2.appendChild(el('span', { 'class': 'sp' }, 'Playsets'));
    h2.appendChild(btn('Close', close)); dlg.appendChild(h2);
    var body = el('div', { 'class': 'pls-body' }); dlg.appendChild(body);
    var left = el('div', { 'class': 'pls-left' }), right = el('div', { 'class': 'pls-right' });
    body.appendChild(left); body.appendChild(right);
    var list = el('div', { 'class': 'pls-list' }), ask = el('div', { 'class': 'pls-ask', style: 'display:none' });
    var tools = el('div', { 'class': 'pls-tools' });
    left.appendChild(list); left.appendChild(ask); left.appendChild(tools);
    var note = el('div', { 'class': 'pls-note' });
    dlg.appendChild(note);

    function save() { saveStore(store); }
    function sel() { return findSet(store, selName); }
    function say(text, err) { note.textContent = text; note.className = 'pls-note' + (err ? ' pls-err' : ''); }
    say('The active playset is the mod list the game starts with. Edits to it are applied when you close this window.');

    function askName(label, initial, done) {
      ask.innerHTML = ''; ask.style.display = '';
      var inp = el('input', { type: 'text', placeholder: label });
      inp.value = initial || '';
      function ok() {
        var n = inp.value.trim(); if (!n) return;
        if (findSet(store, n) && n !== initial) { say('A playset called "' + n + '" already exists.', true); return; }
        ask.style.display = 'none'; done(n);
      }
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') ok(); if (e.key === 'Escape') ask.style.display = 'none'; });
      ask.appendChild(inp); ask.appendChild(btn('OK', ok)); ask.appendChild(btn('Cancel', function () { ask.style.display = 'none'; }));
      inp.focus(); inp.select();
    }
    function addSet(p) { p.name = uniqueName(store, p.name); store.playsets.push(p); save(); selName = p.name; render(); }

    var T = {
      create: function () { askName('Name of the new playset', '', function (n) { addSet({ name: n, mods: [] }); say('New playset "' + n + '": add mods below, or tick them in the launcher after activating it.'); }); },
      duplicate: function () { var p = sel(); if (p) addSet({ name: p.name + ' copy', mods: clone(p.mods) }); },
      rename: function () {
        var p = sel(); if (!p) return;
        askName('New name', p.name, function (n) { if (store.active === p.name) store.active = n; p.name = n; selName = n; save(); render(); });
      },
      remove: function (b) {
        var p = sel(); if (!p) return;
        if (p.name === store.active) { say('This is the active playset. Activate another one before deleting it.', true); return; }
        if (b.getAttribute('data-confirm') !== p.name) { b.setAttribute('data-confirm', p.name); b.textContent = 'Really delete?'; return; }
        store.playsets.splice(store.playsets.indexOf(p), 1); save(); selName = store.active; render();
      },
      exportFile: function () {
        var p = sel(); if (!p) return;
        var f; try { f = electron.remote.dialog.showSaveDialog(electron.remote.getCurrentWindow(), { title: 'Export playset', defaultPath: p.name.replace(/[\\/:*?"<>|]/g, '_') + '.playset.json', filters: [{ name: 'Playset', extensions: ['json'] }] }); } catch (e) { say(e.message, true); return; }
        if (!f) return;
        fs.writeFileSync(f, exportText([p])); say('Exported to ' + f);
      },
      importFile: function () {
        var fl; try { fl = electron.remote.dialog.showOpenDialog(electron.remote.getCurrentWindow(), { title: 'Import playsets', properties: ['openFile', 'multiSelections'], filters: [{ name: 'Playsets', extensions: ['json'] }] }); } catch (e) { say(e.message, true); return; }
        if (!fl || !fl.length) return;
        var n = 0;
        try { fl.forEach(function (f) { parseImport(fs.readFileSync(f, 'utf8')).forEach(function (p) { addSet(p); n++; }); }); say('Imported ' + n + ' playset' + (n > 1 ? 's' : '') + '.'); }
        catch (e) { say('Import failed: ' + e.message, true); }
      },
      copy: function () { var p = sel(); if (!p) return; electron.clipboard.writeText(exportText([p])); say('Copied "' + p.name + '" to the clipboard. Paste it into a text file or a message to share it.'); },
      paste: function () {
        try { var l = parseImport(electron.clipboard.readText()); l.forEach(addSet); say('Pasted ' + l.length + ' playset' + (l.length > 1 ? 's' : '') + '.'); }
        catch (e) { say('The clipboard does not hold a playset (' + e.message + ').', true); }
      }
    };
    [['New', T.create, 'Create an empty playset'], ['Duplicate', T.duplicate, 'Copy the selected playset'],
     ['Rename', T.rename, ''], ['Delete', T.remove, ''],
     ['Import…', T.importFile, 'Import playsets from a file'], ['Export…', T.exportFile, 'Save the selected playset to a file'],
     ['Copy', T.copy, 'Copy the selected playset to the clipboard'], ['Paste', T.paste, 'Add a playset from the clipboard']
    ].forEach(function (t) { var b = btn(t[0], function () { t[1](b); }, '', t[2]); tools.appendChild(b); });

    function render() {
      var ids = byUuid(liveData());
      list.innerHTML = '';
      store.playsets.forEach(function (p) {
        var miss = p.mods.filter(function (m) { return !ids[m.pack]; }).length;
        var it = el('div', { 'class': 'pls-item' + (p.name === selName ? ' sel' : '') });
        var n = el('div', { 'class': 'n' }, p.name);
        if (p.name === store.active) n.appendChild(el('span', { 'class': 'pls-tag' }, 'ACTIVE'));
        it.appendChild(n);
        it.appendChild(el('div', { 'class': 'm' }, p.mods.length + ' mod' + (p.mods.length === 1 ? '' : 's') + (miss ? ', ' + miss + ' not installed' : '')));
        it.addEventListener('click', function () { selName = p.name; render(); });
        list.appendChild(it);
        if (p.name === selName && !scrolled) { scrolled = true; setTimeout(function () { it.scrollIntoView({ block: 'nearest' }); }, 0); }
      });
      [].forEach.call(tools.querySelectorAll('button[data-confirm]'), function (b) { b.removeAttribute('data-confirm'); b.textContent = 'Delete'; });
      renderSet(ids);
    }

    function renderSet(ids) {
      right.innerHTML = '';
      var p = sel();
      var head = el('div', { 'class': 'pls-head' });
      head.appendChild(el('div', { 'class': 't' }, p ? p.name : ''));
      if (p && p.name !== store.active) head.appendChild(btn('Activate', function () { store.active = p.name; save(); veil.remove(); activate(p.name); }, '', 'Make this the launcher\'s mod list'));
      else if (p) head.appendChild(el('span', { 'class': 'pls-tag' }, 'ACTIVE'));
      right.appendChild(head);
      var box = el('div', { 'class': 'pls-mods' }); right.appendChild(box);
      if (!p) return;
      var filled = false;  // installed mods from an imported playset: record their Workshop id and title
      p.mods.forEach(function (m, i) {
        if (!ids[m.pack] || (m.workshop && m.title)) return;
        var d = describe(ids[m.pack]);
        if ((d.workshop && !m.workshop) || (d.title && !m.title)) { p.mods[i] = Object.assign({}, d, m, { workshop: m.workshop || d.workshop, title: m.title || d.title }); filled = true; }
      });
      if (filled) save();
      if (!p.mods.length) box.appendChild(el('div', { 'class': 'pls-empty' }, 'No mods yet. Add them below. The top of the list loads first and wins over the mods below it.'));
      p.mods.forEach(function (m, i) {
        var e = ids[m.pack];
        var row = el('div', { 'class': 'pls-mod', draggable: 'true' });
        row.appendChild(el('div', { 'class': 'i' }, String(i + 1)));
        var x = el('div', { 'class': 'x' });
        x.appendChild(el('div', {}, title(m, e)));
        x.appendChild(el('div', { 'class': 'p' }, m.pack + (m.workshop ? '  ·  Workshop ' + m.workshop : '')));
        row.appendChild(x);
        if (!e) {
          row.appendChild(el('span', { 'class': 'miss' }, 'Not installed'));
          if (m.workshop) row.appendChild(btn('Workshop', function () { openWorkshop(m.workshop); }, '', 'Open the Workshop page in Steam to subscribe'));
        }
        row.appendChild(btn('▲', function () { move(i, i - 1); }, '', 'Move up (loads earlier, wins)'));
        row.appendChild(btn('▼', function () { move(i, i + 1); }, '', 'Move down'));
        row.appendChild(btn('✕', function () { p.mods.splice(i, 1); save(); render(); }, '', 'Remove from this playset'));
        row.addEventListener('dragstart', function (ev) { dragFrom = i; row.classList.add('drag'); ev.dataTransfer.setData('text', String(i)); });
        row.addEventListener('dragend', function () { row.classList.remove('drag'); });
        row.addEventListener('dragover', function (ev) { ev.preventDefault(); row.classList.add('over'); });
        row.addEventListener('dragleave', function () { row.classList.remove('over'); });
        row.addEventListener('drop', function (ev) { ev.preventDefault(); row.classList.remove('over'); if (dragFrom >= 0) move(dragFrom, i); dragFrom = -1; });
        box.appendChild(row);
      });
      function move(a, b) {
        if (b < 0 || b >= p.mods.length || a === b) return;
        var m = p.mods.splice(a, 1)[0]; p.mods.splice(b, 0, m); save(); render();
      }
      var add = el('div', { 'class': 'pls-add' });
      var pick = el('select');
      pick.appendChild(el('option', { value: '' }, 'Add an installed mod…'));
      var have = {}; p.mods.forEach(function (m) { have[m.pack] = 1; });
      ofGame(liveData()).filter(function (m) { return !have[m.uuid]; })
        .sort(function (a, b) { return String(a.name || a.uuid).localeCompare(String(b.name || b.uuid)); })
        .forEach(function (m) { pick.appendChild(el('option', { value: m.uuid }, (m.name || m.uuid) + (m.name && m.name.toLowerCase() !== m.uuid ? '  (' + m.uuid + ')' : ''))); });
      add.appendChild(pick);
      add.appendChild(btn('Add to top', function () { addMod(true); }));
      add.appendChild(btn('Add to bottom', function () { addMod(false); }));
      function addMod(top) {
        var u = pick.value; if (!u) return;
        var d = describe(ids[u]);
        if (top) p.mods.unshift(d); else p.mods.push(d);
        save(); render();
      }
      right.appendChild(add);
    }

    function close() {
      veil.remove();
      var s = loadStore(), now = JSON.stringify(findSet(s, s.active) || null);
      var bar = document.getElementById('pls-bar'); if (bar) bar._fill();
      if (now !== startActive) activate(s.active);  // the active playset changed in here: rewrite the launcher list
    }
    veil.addEventListener('mousedown', function (ev) { if (ev.target === veil) close(); });
    document.addEventListener('keydown', function esc(ev) {
      if (!document.body.contains(veil)) { document.removeEventListener('keydown', esc); return; }
      if (ev.key === 'Escape' && ask.style.display === 'none') close();
    });
    document.body.appendChild(veil);
    render();
    if (opts.create) T.create();
  }

  // ---------------------------------------------------------------- mount
  function mount() {
    if (localStorage.getItem(REOPEN)) {
      var link = document.querySelector('[data-ca-button="game_menu_mod_manager"]');
      if (link) { localStorage.removeItem(REOPEN); link.click(); }
    }
    var host = document.querySelector('app-mod-manager header .right-side');
    if (!host || document.getElementById('pls-bar')) return;
    host.insertBefore(buildBar(), host.firstChild);
  }
  function start() {
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    new MutationObserver(mount).observe(document.body, { childList: true, subtree: true });
    setInterval(function () {
      try {
        syncActive();
        var b = document.getElementById('pls-bar');
        if (b && document.activeElement !== b.querySelector('select')) b._fill();
      } catch (e) { console.error('[playsets]', e); }
    }, 2000);
    mount();
  }
  window.__twPlaysets = { loadStore: loadStore, activate: activate, openManager: openManager, mergeActive: mergeActive, parseImport: parseImport, syncActive: syncActive };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

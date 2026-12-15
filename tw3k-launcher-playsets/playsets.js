/* TW3K launcher playsets (local patch).
 * Adds a "Playset" picker to the mod manager header. Choosing a playset rewrites the launcher's
 * 20190104-moddata.dat (which mods are active, and their order) and reloads the page; the launcher
 * then shows that list and writes used_mods.txt from it when you press Play.
 * Playsets live in <AppData>\The Creative Assembly\Launcher\playsets.json (editable; a list of mod uuids,
 * top of the launcher list first). "Save" stores the current active list under a name.
 * Loaded from index.html BEFORE main.bundle.js, so a pending switch is applied before Angular reads the file.
 */
(function () {
  'use strict';
  var fs, path;
  try { fs = require('fs'); path = require('path'); } catch (e) { console.error('[playsets] no node', e); return; }
  var GAME = 'threekingdoms';
  var PENDING = 'tw-playset-pending';

  function launcherDir() {
    var appdata = process.env.APPDATA;
    if (!appdata) { try { appdata = require('electron').remote.app.getPath('appData'); } catch (e) {} }
    return path.join(appdata, 'The Creative Assembly', 'Launcher');
  }
  var DIR = launcherDir();
  var MODDATA = path.join(DIR, '20190104-moddata.dat');
  var SETS = path.join(DIR, 'playsets.json');

  var COMMON_TAIL = ['@bars_camera.pack', '@bars_dust.pack', 'levie_improveduiperformance.pack', 'nq_immediate_music.pack'];
  var DEFAULTS = { version: 1, game: GAME, playsets: [
    { name: 'Vanilla', mods: ['vi_fonts_fix.pack', 'nhoquyen_viethoa.pack'].concat(COMMON_TAIL) },
    { name: '307 BC', mods: ['vi_fonts_fix.pack', 'rtz307bc_vi.pack', 'nhoquyen_viethoa.pack', '!rtz_era_307bc.pack'].concat(COMMON_TAIL) },
    { name: '384', mods: ['vi_fonts_fix.pack', 'rtz384_40_vi.pack', '!!rtz_era_384_40.pack', 'nhoquyen_viethoa.pack'].concat(COMMON_TAIL) },
    { name: '1644', mods: ['vi_fonts_fix.pack', 'ming1644_battle_vi.pack', 'ming1644_taizi_vi.pack', 'ming1644_vi.pack',
      'nhoquyen_viethoa.pack', '1644zhandouhuopijianrong.pack', '!!!!ming_submod_units_update1_v12.pack', '1644qiangpaoyouhua.pack',
      '!ming1644_taizi.pack', 'ming1644.pack', 'ming_models.pack'].concat(COMMON_TAIL) }
  ] };

  function readJSON(p, fallback) { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch (e) { return fallback; } }
  function loadSets() {
    var s = readJSON(SETS, null);
    if (!s || !Array.isArray(s.playsets)) { s = JSON.parse(JSON.stringify(DEFAULTS)); saveSets(s); }
    return s;
  }
  function saveSets(s) { fs.writeFileSync(SETS, JSON.stringify(s, null, 2)); }
  function readModdata() { return readJSON(MODDATA, null); }
  function activeList(data) {
    return data.filter(function (m) { return m.game === GAME && m.active; })
      .sort(function (a, b) { return a.order - b.order; }).map(function (m) { return m.uuid; });
  }

  // Find <workshop>/content/779340/<id>/<pack> whose lowercased file name is uuid; the Workshop root is taken
  // from an existing Workshop entry's packfile (e.g. "S:/steamapps/workshop/content/779340/123/x.pack").
  function findWorkshop(uuid, mine) {
    var root = null;
    mine.some(function (m) { var i = (m.packfile || '').indexOf('/workshop/content/779340/'); if (i >= 0) root = m.packfile.slice(0, i + 25); return !!root; });
    if (!root) return null;
    var dirs; try { dirs = fs.readdirSync(root); } catch (e) { return null; }
    for (var d = 0; d < dirs.length; d++) {
      var files; try { files = fs.readdirSync(root + dirs[d]); } catch (e) { continue; }
      for (var f = 0; f < files.length; f++) {
        if (files[f].toLowerCase() === uuid) {
          var max = mine.reduce(function (a, m) { return Math.max(a, m.order || 0); }, 0);
          return { uuid: uuid, order: max + 1, active: false, game: GAME, packfile: root + dirs[d] + '/' + files[f],
                   name: files[f], short: '', category: 'campaign', owned: false };
        }
      }
    }
    return null;
  }

  // Rewrite moddata.dat so exactly the playset's mods are active, in its order; the rest keep their relative order below.
  function applyToFile(set) {
    var data = readModdata();
    if (!data) return { missing: set.mods.slice() };
    var mine = data.filter(function (m) { return m.game === GAME; });
    var byId = {}; mine.forEach(function (m) { byId[m.uuid] = m; });
    // Newly subscribed Workshop mods are only known to Angular in memory until the launcher saves its list,
    // so a switch made before that would silently drop them: register them from the Workshop folder here.
    set.mods.filter(function (u) { return !byId[u]; }).forEach(function (u) {
      var m = findWorkshop(u, mine);
      if (m) { data.push(m); mine.push(m); byId[u] = m; console.log('[playsets] registered workshop mod', u, m.packfile); }
    });
    var missing = set.mods.filter(function (u) { return !byId[u]; });
    var want = set.mods.filter(function (u) { return byId[u]; });
    var rest = mine.filter(function (m) { return want.indexOf(m.uuid) < 0; }).sort(function (a, b) { return a.order - b.order; });
    var order = want.map(function (u) { return byId[u]; }).concat(rest);
    order.forEach(function (m, i) { m.order = i + 1; m.active = i < want.length; });
    fs.writeFileSync(MODDATA + '.before-playset', fs.readFileSync(MODDATA));
    fs.writeFileSync(MODDATA, JSON.stringify(data));
    localStorage.setItem('mod-reordered.' + GAME, 'TRUE');
    return { missing: missing };
  }

  // location.reload() is swallowed by the launcher's will-navigate guard (main.js blocks all navigation);
  // reloading through webContents does not emit will-navigate.
  function reloadPage() {
    try { require('electron').remote.getCurrentWebContents().reloadIgnoringCache(); }
    catch (e) { console.error('[playsets] webContents reload failed', e); location.reload(); }
  }

  // 1) startup: finish a switch requested before the reload (Angular has not read the file yet)
  var pending = localStorage.getItem(PENDING);
  if (pending) {
    localStorage.removeItem(PENDING);
    var set0 = loadSets().playsets.filter(function (p) { return p.name === pending; })[0];
    if (set0) { try { var r0 = applyToFile(set0); localStorage.setItem('tw-playset-missing', r0.missing.join(', ')); console.log('[playsets] applied at startup:', set0.name, r0.missing.length ? 'missing ' + r0.missing.join(', ') : ''); } catch (e) { console.error('[playsets]', e); } }
  }

  // 2) UI
  var CSS = '.mod-playset{display:flex;align-items:center;margin-right:18px;color:#ddd;font-size:14px}' +
    '.mod-playset svg{width:22px;height:22px;fill:#ddd;margin-right:6px}' +
    '.mod-playset span.lbl{margin-right:8px;text-transform:uppercase;letter-spacing:.5px}' +
    '.mod-playset select,.mod-playset input{background:#1d1d1d;color:#eee;border:1px solid #555;border-radius:2px;height:32px;padding:0 6px;font-size:14px}' +
    '.mod-playset select{min-width:120px}.mod-playset input{width:110px;margin-left:6px}' +
    '.mod-playset button{background:#3a3a3a;color:#eee;border:1px solid #666;border-radius:2px;height:32px;margin-left:6px;padding:0 10px;cursor:pointer;font-size:13px}' +
    '.mod-playset button:hover{background:#555}.mod-playset .warn{color:#e8b04a;margin-left:8px;font-size:12px;max-width:260px}';

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  function build() {
    var bar = el('div', { 'class': 'mod-playset', id: 'tw-playset-bar' });
    bar.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 6H2v14c0 1.1.9 2 2 2h14v-2H4V6zm16-4H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-1 9H9V9h10v2zm-4 4H9v-2h6v2zm4-8H9V5h10v2z"/></svg>';
    bar.appendChild(el('span', { 'class': 'lbl' }, 'Playset'));
    var sel = el('select', { title: 'Switch the active mod list' });
    var save = el('button', { type: 'button', title: 'Save the current active mods as a playset' }, 'Save');
    var name = el('input', { type: 'text', placeholder: 'name', style: 'display:none' });
    var warn = el('span', { 'class': 'warn' });
    bar.appendChild(sel); bar.appendChild(save); bar.appendChild(name); bar.appendChild(warn);

    function current() {
      var data = readModdata(); if (!data) return null;
      var act = activeList(data).join('|');
      var hit = loadSets().playsets.filter(function (p) { return p.mods.join('|') === act; })[0];
      return hit ? hit.name : null;
    }
    function fill() {
      var sets = loadSets().playsets, cur = current();
      sel.innerHTML = '';
      if (!cur) sel.appendChild(el('option', { value: '' }, '(custom)'));
      sets.forEach(function (p) { var o = el('option', { value: p.name }, p.name); if (p.name === cur) o.selected = true; sel.appendChild(o); });
      var miss = localStorage.getItem('tw-playset-missing');
      warn.textContent = miss ? 'Not installed: ' + miss : '';
      warn.title = warn.textContent;
    }
    sel.addEventListener('change', function () {
      if (!sel.value) return;
      var set = loadSets().playsets.filter(function (p) { return p.name === sel.value; })[0];
      if (!set) return;
      try { applyToFile(set); } catch (e) { warn.textContent = 'Failed: ' + e.message; return; }
      localStorage.setItem(PENDING, set.name);  // re-applied at startup in case the page saves its old list first
      console.log('[playsets] switching to', set.name);
      reloadPage();
    });
    save.addEventListener('click', function () {
      if (name.style.display === 'none') {
        name.style.display = ''; name.value = sel.value || ''; name.focus(); name.select(); save.textContent = 'OK'; return;
      }
      var n = name.value.trim();
      name.style.display = 'none'; save.textContent = 'Save';
      if (!n) return;
      var data = readModdata(); if (!data) return;
      var s = loadSets(), mods = activeList(data);
      var ex = s.playsets.filter(function (p) { return p.name === n; })[0];
      if (ex) ex.mods = mods; else s.playsets.push({ name: n, mods: mods });
      saveSets(s); fill();
    });
    name.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter') save.click();
      if (ev.key === 'Escape') { name.style.display = 'none'; save.textContent = 'Save'; }
    });
    fill();
    bar._fill = fill;
    return bar;
  }

  function mount() {
    var host = document.querySelector('app-mod-manager header .right-side');
    if (!host || document.getElementById('tw-playset-bar')) return;
    host.insertBefore(build(), host.firstChild);
  }
  function start() {
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    new MutationObserver(mount).observe(document.body, { childList: true, subtree: true });
    // keep the (custom)/name display in sync after manual changes, which the launcher saves on its own
    setInterval(function () { var b = document.getElementById('tw-playset-bar'); if (b && document.activeElement !== b.querySelector('select')) b._fill(); }, 4000);
    mount();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

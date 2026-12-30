/* Shared engine for the fill-in tools on NexalyPlanner template pages.
   Each tool file registers {title, defaults, shape, view, outs, sheet, ...}. Everything runs in the browser;
   nothing typed here is sent anywhere. view/outs/sheet return HTML strings, so scripts/build-template-tools.cjs
   can put the first render into the page itself. Every user value must go through esc(). */
(function (root) {
  'use strict';
  var T = { tools: {} };

  // ---- text, numbers, money ----
  T.esc = function (v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  };
  var esc = T.esc;
  T.num = function (v) {
    var s = String(v == null ? '' : v).replace(/[^0-9.\-]/g, '');
    if (!/\d/.test(s)) return null;
    var n = Number(s); return isFinite(n) ? n : null;
  };
  T.cents = function (n) { return Math.round((n + (n < 0 ? -1e-9 : 1e-9)) * 100) / 100; };
  T.money = function (n, cur, whole) {
    n = T.cents(n || 0);
    var d = whole && n === Math.round(n) ? 0 : 2, p = Math.abs(n).toFixed(d).split('.');
    return (n < 0 ? '-' : '') + (cur == null ? '$' : cur) + p[0].replace(/\B(?=(\d{3})+$)/g, ',') + (p[1] ? '.' + p[1] : '');
  };
  T.int = function (n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, ','); };

  // ---- dates: ISO strings, calculated in UTC so daylight saving never moves a day ----
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAY = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  T.MON = MON; T.DAY = DAY;
  T.iso = function (y, m, d) { return y + '-' + pad(m) + '-' + pad(d); };
  T.ms = function (iso) {
    var m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(iso || ''); if (!m) return null;
    var t = Date.UTC(+m[1], +m[2] - 1, +m[3]); return new Date(t).getUTCDate() === +m[3] ? t : null;
  };
  function fromMs(t) { var d = new Date(t); return T.iso(d.getUTCFullYear(), d.getUTCMonth() + 1, d.getUTCDate()); }
  T.addDays = function (iso, n) { var t = T.ms(iso); return t == null ? '' : fromMs(t + n * 864e5); };
  T.addMonths = function (iso, n) {
    if (T.ms(iso) == null) return '';
    var y = +iso.slice(0, 4), m = +iso.slice(5, 7) - 1 + n, d = +iso.slice(8);
    y += Math.floor(m / 12); m = ((m % 12) + 12) % 12;
    return T.iso(y, m + 1, Math.min(d, new Date(Date.UTC(y, m + 1, 0)).getUTCDate()));
  };
  T.days = function (a, b) { var x = T.ms(a), y = T.ms(b); return x == null || y == null ? null : Math.round((y - x) / 864e5); };
  T.dow = function (iso) { return new Date(T.ms(iso)).getUTCDay(); };
  T.monday = function (iso) { return T.addDays(iso, -((T.dow(iso) + 6) % 7)); };
  T.today = function () { var d = new Date(); return T.iso(d.getFullYear(), d.getMonth() + 1, d.getDate()); };
  T.date = function (iso, style) {
    if (T.ms(iso) == null) return '';
    var m = MON[+iso.slice(5, 7) - 1], d = +iso.slice(8), y = iso.slice(0, 4);
    if (style === 'short') return m.slice(0, 3) + ' ' + d;
    return (style === 'long' ? m : m.slice(0, 3)) + ' ' + d + ', ' + y;
  };

  // ---- state paths ----
  T.get = function (s, path) { return path.split('.').reduce(function (o, k) { return o == null ? undefined : o[k]; }, s); };
  T.set = function (s, path, v) {
    var k = path.split('.'), last = k.pop();
    var o = k.reduce(function (p, q) { return p == null ? undefined : p[q]; }, s);
    if (o && Object.prototype.hasOwnProperty.call(o, last)) o[last] = v;
  };
  T.copy = function (o) { return JSON.parse(JSON.stringify(o)); };
  /* Keep only data that has the shape the tool expects, so a wrong or edited backup cannot break the page.
     In a shape, an array holds one sample item and an object with a "*" key is a map keyed by date. */
  T.conform = function (shape, v) {
    if (Array.isArray(shape)) return Array.isArray(v) ? v.slice(0, 1000).map(function (x) { return T.conform(shape[0], x); }) : [];
    if (shape && typeof shape === 'object') {
      var out = {}; v = v && typeof v === 'object' && !Array.isArray(v) ? v : {};
      if (shape['*']) Object.keys(v).filter(function (k) { return /^\d{4}-\d\d-\d\d$/.test(k); }).forEach(function (k) { out[k] = T.conform(shape['*'], v[k]); });
      else Object.keys(shape).forEach(function (k) { out[k] = Object.prototype.hasOwnProperty.call(v, k) ? T.conform(shape[k], v[k]) : T.conform(shape[k]); });
      return out;
    }
    if (typeof shape === 'boolean') return v === true;
    return typeof v === 'string' || typeof v === 'number' ? String(v).slice(0, 5000) : shape;
  };

  // ---- form pieces ----
  function attrs(o) { return Object.keys(o || {}).map(function (k) { return ' ' + k + '="' + esc(o[k]) + '"'; }).join(''); }
  /* f(state, label, path, type, extra attributes). data-r re-renders the form after a change. */
  T.f = function (s, label, path, type, x) {
    var v = T.get(s, path), wide = x && x.wide; x = Object.assign({}, x); delete x.wide;
    var cls = wide ? ' class="tt-wide"' : '';
    if (type === 'area') return '<label' + cls + '><span>' + esc(label) + '</span><textarea data-m="' + esc(path) + '"' + attrs(x) + '>' + esc(v) + '</textarea></label>';
    if (type === 'check') return '<label class="tt-check"><input type="checkbox" data-m="' + esc(path) + '"' + (v ? ' checked' : '') + attrs(x) + '><span>' + esc(label) + '</span></label>';
    if (type === 'number') x = Object.assign({ step: 'any', inputmode: 'decimal' }, x);
    return '<label' + cls + '><span>' + esc(label) + '</span><input type="' + (type || 'text') + '" data-m="' + esc(path) + '" value="' + esc(v) + '"' + attrs(x) + '></label>';
  };
  T.sel = function (s, label, path, options, x) {
    var v = T.get(s, path), wide = x && x.wide; x = Object.assign({}, x); delete x.wide;
    return '<label' + (wide ? ' class="tt-wide"' : '') + '><span>' + esc(label) + '</span><select data-m="' + esc(path) + '"' + attrs(x) + '>' + options.map(function (o) {
      return '<option value="' + esc(o[0]) + '"' + (String(o[0]) === String(v) ? ' selected' : '') + '>' + esc(o[1]) + '</option>';
    }).join('') + '</select></label>';
  };
  T.btn = function (label, action, x) { return '<button type="button" data-a="' + esc(action) + '"' + attrs(x) + '>' + esc(label) + '</button>'; };
  /* rows(state, 'items', '2fr 1fr', [[label, key, type or options, attributes]], 'Add item') */
  T.rows = function (s, list, cols, fields, addLabel) {
    var style = ' style="grid-template-columns:' + cols + ' 76px"';
    return '<div class="tt-row tt-headrow" aria-hidden="true"' + style + '>' + fields.map(function (c) { return '<span>' + esc(c[0]) + '</span>'; }).join('') + '<span></span></div>' +
      T.get(s, list).map(function (row, i) {
        return '<div class="tt-row" role="group" aria-label="Row ' + (i + 1) + '"' + style + '>' + fields.map(function (c) {
          var p = list + '.' + i + '.' + c[1];
          return Array.isArray(c[2]) ? T.sel(s, c[0], p, c[2], c[3]) : T.f(s, c[0], p, c[2], c[3]);
        }).join('') + T.btn('Remove', 'del:' + list + ':' + i, { 'aria-label': 'Remove row ' + (i + 1) }) + '</div>';
      }).join('') + '<div class="tt-bar">' + T.btn(addLabel, 'add:' + list) + '</div>';
  };
  T.stats = function (list) { return '<div class="tt-stats">' + list.map(function (x) { return '<div class="tt-stat"><b>' + esc(x[1]) + '</b>' + esc(x[0]) + '</div>'; }).join('') + '</div>'; };
  T.warn = function (list) { return list.length ? '<div class="tt-warn">' + list.map(esc).join('<br>') + '</div>' : ''; };
  T.table = function (head, rows, numeric) { // cells must already be safe HTML
    function cls(i) { return (numeric || []).indexOf(i) > -1 ? ' class="n"' : ''; }
    return '<table><thead><tr>' + head.map(function (h, i) { return '<th scope="col"' + cls(i) + '>' + h + '</th>'; }).join('') + '</tr></thead><tbody>' +
      rows.map(function (r) { return '<tr>' + r.map(function (c, i) { return '<td' + cls(i) + '>' + c + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table>';
  };
  T.credit = '<p class="tt-credit">Made free at nexalyplanner.com</p>';
  T.doc = function (html) { return '<div class="tt-doc">' + html + T.credit + '</div>'; };

  // ---- spreadsheet text ----
  /* Reads cells copied from Excel or Sheets (tabs) or CSV with quotes. */
  T.parseCells = function (text) {
    var sep = text.indexOf('\t') > -1 ? '\t' : ',', rows = [], row = [], cell = '', q = false;
    text = text.replace(/\r\n?/g, '\n');
    for (var i = 0; i < text.length; i++) {
      var c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
      else if (c === '"' && cell === '') q = true;
      else if (c === sep) { row.push(cell.trim()); cell = ''; }
      else if (c === '\n') { row.push(cell.trim()); rows.push(row); row = []; cell = ''; }
      else cell += c;
    }
    row.push(cell.trim()); rows.push(row);
    return rows.filter(function (r) { return r.some(Boolean); });
  };
  T.csv = function (rows) {
    return '\ufeff' + rows.map(function (r) {
      return r.map(function (v) {
        v = String(v == null ? '' : v);
        if (/^[=+\-@\t\r]/.test(v) && !/^-?\d+(\.\d+)?$/.test(v)) v = "'" + v; // text must not run as a formula
        return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
      }).join(',');
    }).join('\r\n') + '\r\n';
  };

  /* First render of a tool, used by the page build and by mount(). */
  T.form = function (tool, s) {
    var outs = tool.outs ? tool.outs(s) : {};
    return tool.view(s).replace(/<div data-out="([a-z]+)"><\/div>/g, function (_, k) { return '<div data-out="' + k + '">' + (outs[k] || '') + '</div>'; });
  };
  T.section = function (id) {
    var tool = T.tools[id], s = tool.defaults();
    return '<section class="worksheet tt" id="planner" data-tt="' + id + '" aria-labelledby="planner-title"><div class="tt-ui">' +
      '<h2 id="planner-title">' + esc(tool.title) + '</h2><p class="tt-lead">' + esc(tool.lead) + '</p>' +
      '<div class="tt-bar"><button type="button" id="tool-sample">See a filled example</button></div>' +
      '<div class="tt-form">' + T.form(tool, s) + '</div>' +
      '<div class="tt-foot"><div class="tt-bar"><button type="button" class="tt-main" id="tool-print">' + esc(tool.printLabel || 'Print or save as PDF') + '</button>' +
      '<button type="button" id="tool-save">Save on this device</button>' + (tool.csv ? '<button type="button" id="tool-csv">Download CSV</button>' : '') +
      '<button type="button" id="tool-json">Download backup</button><label class="tt-file">Open backup<input type="file" id="tool-import" accept=".json,application/json"></label>' +
      '<button type="button" id="tool-clear">Clear all</button></div>' +
      '<p class="tt-msg" id="tool-message" role="status"></p>' +
      '<p class="tt-hint">' + esc(tool.privacy || 'What you type stays in this browser and is not sent to us. After you press Save once, later changes save by themselves on this device. Download a backup to move it to another device.') + '</p></div>' +
      '<noscript><p class="tt-warn">This tool needs JavaScript. The free files below work without it.</p></noscript>' +
      '<h3>Print preview</h3></div><div class="print-sheet"></div></section>';
  };

  T.mount = function (el) {
    var id = el.getAttribute('data-tt'), tool = T.tools[id], key = 'nexaly-template-tool:' + id;
    var $ = function (q) { return el.querySelector(q); };
    var form = $('.tt-form'), sheet = $('.print-sheet'), msg = $('#tool-message'), saved = false, saveTimer, sheetTimer, shown = {}, pressed = false, redraw = false;
    var pageStyle = document.createElement('style'); document.head.appendChild(pageStyle);
    var state = fresh(tool.defaults());
    function fresh(s) { if (tool.init) tool.init(s); return s; }
    function say(t) { msg.textContent = t; }
    function store(announce) {
      try { localStorage.setItem(key, JSON.stringify(state)); saved = true; if (announce) say('Saved on this device. Changes now save by themselves.'); }
      catch (e) { saved = false; say('This browser did not allow saving. Use Download backup instead.'); }
    }
    function fit() {
      var p = sheet.querySelector('.tt-page'); if (!p) return;
      sheet.style.setProperty('--tt-zoom', 1);
      var room = sheet.clientWidth - 28, w = p.offsetWidth;
      sheet.style.setProperty('--tt-zoom', w ? Math.min(1, room / w) : 1);
    }
    function drawSheet() { var r = tool.sheet(state); sheet.innerHTML = r.html; pageStyle.textContent = '@page{' + (r.page || 'margin:12mm') + '}'; fit(); }
    function update() {
      var outs = tool.outs ? tool.outs(state) : {};
      Object.keys(outs).forEach(function (k) { var n = form.querySelector('[data-out="' + k + '"]'); if (n && shown[k] !== outs[k]) { n.innerHTML = outs[k]; shown[k] = outs[k]; } });
      clearTimeout(sheetTimer); sheetTimer = setTimeout(drawSheet, 120);
      if (saved) { clearTimeout(saveTimer); saveTimer = setTimeout(store, 400); }
    }
    function render() {
      var a = document.activeElement, m = a && form.contains(a) && (a.getAttribute('data-m') || a.getAttribute('data-a')), attr = a && a.getAttribute('data-m') ? 'data-m' : 'data-a';
      form.innerHTML = T.form(tool, state); shown = {};
      if (m) { var n = form.querySelector('[' + attr + '="' + m + '"]'); if (n) n.focus(); }
      update();
    }
    function download(name, type, text) {
      var u = URL.createObjectURL(text instanceof Blob ? text : new Blob([text], { type: type })), l = document.createElement('a');
      l.href = u; l.download = name; document.body.appendChild(l); l.click(); l.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 2000);
    }
    var api = { root: el, form: form, say: say, download: download, render: render, update: update,
      out: function (k, html) { var n = form.querySelector('[data-out="' + k + '"]'); if (n) n.innerHTML = html; } };

    form.addEventListener('input', function (e) {
      var m = e.target.getAttribute('data-m'); if (!m) return;
      T.set(state, m, e.target.type === 'checkbox' ? e.target.checked : e.target.value); update();
    });
    form.addEventListener('change', function (e) {
      if (!e.target.hasAttribute('data-m') || !e.target.hasAttribute('data-r')) return;
      if (tool.changed) tool.changed(state, e.target.getAttribute('data-m'));
      // Wait until focus has moved on, and never replace a button while it is being pressed.
      if (pressed) redraw = true; else setTimeout(render, 0);
    });
    document.addEventListener('pointerdown', function () { pressed = true; }, true);
    ['pointerup', 'pointercancel'].forEach(function (n) {
      document.addEventListener(n, function () { pressed = false; if (redraw) { redraw = false; setTimeout(render, 60); } }, true);
    });
    form.addEventListener('click', function (e) {
      var b = e.target.closest('[data-a]'); if (!b) return;
      var p = b.getAttribute('data-a').split(':'), list;
      if (p[0] === 'add') {
        list = T.get(state, p[1]); if (list.length >= 500) { say('That is the most rows this page can hold.'); return; }
        list.push(tool.blank(p[1], state)); if (tool.added) tool.added(state, p[1]); render();
        var row = form.querySelector('[data-m^="' + p[1] + '.' + (list.length - 1) + '."]'); if (row) row.focus();
      } else if (p[0] === 'del') {
        list = T.get(state, p[1]); list.splice(+p[2], 1); if (!list.length && !(tool.mayEmpty || []).includes(p[1])) list.push(tool.blank(p[1], state));
        if (tool.removed) tool.removed(state, p[1], +p[2]);
        render(); var add = form.querySelector('[data-a="add:' + p[1] + '"]'); if (add) add.focus({ preventScroll: true });
      } else if (tool.actions && tool.actions[p[0]] && tool.actions[p[0]](state, p.slice(1).join(':'), api) !== false) render();
    });
    $('#tool-sample').addEventListener('click', function () {
      if (dirty() && !confirm('Replace what you have entered with the example?')) return;
      state = tool.example(); saved = false; render(); say('This is a made-up example. It is not saved unless you press Save. Clear all starts a blank one.');
    });
    function dirty() { return JSON.stringify(state) !== JSON.stringify(fresh(tool.defaults())) && JSON.stringify(state) !== JSON.stringify(tool.example()); }
    $('#tool-save').addEventListener('click', function () { store(true); });
    $('#tool-print').addEventListener('click', function () {
      clearTimeout(sheetTimer); drawSheet();
      var problem = tool.check && tool.check(state); if (problem) { say(problem); return; }
      window.print();
    });
    if ($('#tool-csv')) $('#tool-csv').addEventListener('click', function () { download(id + '.csv', 'text/csv;charset=utf-8', T.csv(tool.csv(state))); say('CSV downloaded. It opens in Excel and Google Sheets.'); });
    $('#tool-json').addEventListener('click', function () { download(id + '-backup-' + T.today() + '.json', 'application/json', JSON.stringify({ tool: id, version: 1, data: state }, null, 1)); say('Backup downloaded.'); });
    $('#tool-import').addEventListener('change', function () {
      var file = this.files[0], input = this; if (!file) return;
      if (file.size > 2e6) { say('That file is too large to be a backup from this page.'); input.value = ''; return; }
      file.text().then(function (t) {
        var d; try { d = JSON.parse(t); } catch (e) { d = null; }
        if (!d || d.tool !== id || !d.data) { say('That file is not a backup from this page.'); return; }
        if (dirty() && !confirm('Replace what is on the page with this backup?')) return;
        state = open(d.data); render(); say('Backup opened.');
      }).catch(function () { say('That file could not be read.'); }).then(function () { input.value = ''; });
    });
    $('#tool-clear').addEventListener('click', function () {
      if (!confirm('Clear everything on this page, including what is saved on this device?')) return;
      try { localStorage.removeItem(key); } catch (e) {}
      clearTimeout(saveTimer); saved = false; state = fresh(tool.defaults()); render(); say('Cleared.');
    });
    function open(data) { var s = T.conform(tool.shape(), data); if (tool.repair) tool.repair(s); return s; }
    window.addEventListener('resize', fit); window.addEventListener('beforeprint', drawSheet);
    try { var old = JSON.parse(localStorage.getItem(key)); if (old) { state = open(old); saved = true; say('Your saved work is loaded.'); } } catch (e) {}
    render(); drawSheet();
  };

  root.NXT = T;
  if (typeof module !== 'undefined' && module.exports) module.exports = T;
  if (typeof document !== 'undefined') {
    var start = function () { document.querySelectorAll('[data-tt]').forEach(T.mount); };
    // Deferred scripts run before DOMContentLoaded, so every tool file has registered by then.
    if (document.readyState === 'complete') start(); else document.addEventListener('DOMContentLoaded', start);
  }
})(typeof window !== 'undefined' ? window : globalThis);

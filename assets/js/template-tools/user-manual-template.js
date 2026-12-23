/* User manual builder: fill in the sections, get a numbered manual with contents. */
(function (T) {
  'use strict';
  var esc = T.esc, LEVEL = ['DANGER', 'WARNING', 'CAUTION', 'NOTICE'];
  function lines(t) { return String(t).split(/\r?\n/).map(function (x) { return x.replace(/^\s*(\d+[.)]|[-•*])\s+/, '').trim(); }).filter(Boolean); }
  function para(t) { return t.trim() ? '<p>' + esc(t.trim()) + '</p>' : ''; }
  function steps(t) { var l = lines(t); return l.length ? '<ol>' + l.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ol>' : ''; }
  function bullets(t) { var l = lines(t); return l.length ? '<ul>' + l.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>' : ''; }
  function sections(s) { // sections left empty are skipped, and the numbers close up
    var fix = s.fixes.filter(function (f) { return f.problem.trim(); }), notes = s.notes.filter(function (n) { return n.text.trim(); }), tasks = s.tasks.filter(function (t) { return t.name.trim() || lines(t.steps).length; });
    return [
      ['About this manual', para(s.about) + (s.reader ? '<p><b>Written for:</b> ' + esc(s.reader) + '</p>' : '')],
      ['Safety and important notices', notes.map(function (n) { return '<div class="keep" style="border:1px solid #b4532f;border-left-width:6px;padding:6px 10px;margin:6px 0"><b>' + esc(n.level) + ':</b> ' + esc(n.text) + '</div>'; }).join('')],
      ['Product overview', para(s.overview)], ['Getting started', (lines(s.need).length ? '<p><b>What you need</b></p>' + bullets(s.need) : '') + (lines(s.setup).length ? '<p><b>Set-up</b></p>' + steps(s.setup) : '')],
      ['How to use it', tasks.map(function (t) { return '<h4 style="font-size:13.5px">' + (esc(t.name) || 'Task') + '</h4>' + steps(t.steps); }).join('')],
      ['Troubleshooting', fix.length ? T.table(['Problem', 'Likely cause', 'What to do'], fix.map(function (f) { return [esc(f.problem), esc(f.cause), esc(f.fix)]; })) : ''],
      ['Care and maintenance', bullets(s.care)], ['Specifications', bullets(s.specs)], ['Help and support', para(s.help)]
    ].filter(function (x) { return x[1]; });
  }
  T.tools['user-manual-template'] = {
    title: 'Write your user manual here',
    lead: 'Fill in the boxes you need. Steps are numbered for you, empty sections are left out, and you get a finished manual with a contents list to print or save as PDF.',
    printLabel: 'Print the manual', sections: sections, lines: lines,
    defaults: function () { return { product: '', version: '1.0', date: '', company: '', about: '', reader: '', notes: [this.blank('notes')], overview: '', need: '', setup: '', tasks: [this.blank('tasks')], fixes: [this.blank('fixes')], care: '', specs: '', help: '' }; },
    shape: function () { return this.defaults(); },
    blank: function (l) { return l === 'notes' ? { level: 'NOTICE', text: '' } : l === 'tasks' ? { name: '', steps: '' } : { problem: '', cause: '', fix: '' }; },
    repair: function (s) { var t = this; ['notes', 'tasks', 'fixes'].forEach(function (k) { if (!s[k].length) s[k].push(t.blank(k)); }); s.notes.forEach(function (n) { if (LEVEL.indexOf(n.level) < 0) n.level = 'NOTICE'; }); },
    example: function () {
      return Object.assign(this.defaults(), { product: 'ShopDay app: end-of-day close', version: '1.2', date: '2026-12-11', company: 'ShopDay (fictional)', about: 'This manual shows how to close the till at the end of each trading day.', reader: 'Shop staff who can already record a sale', notes: [{ level: 'NOTICE', text: 'Finish or cancel every open sale before you start. A closed day cannot be reopened.' }],
        overview: 'Daily close compares the sales in the app with the cash and card totals in the shop.', need: 'A manager PIN\nThe card terminal\nAn internet connection', setup: 'Open the app and sign in.\nCheck that today’s date is shown.', tasks: [{ name: 'Close the day', steps: 'Tap Reports > Daily close. Result: the Daily close screen opens.\nEnter the card terminal total in Card total.\nCount the cash and enter each count. Result: the app shows counted and expected cash.\nTap Finish close and enter the manager PIN. Result: “Day closed” appears.' }],
        fixes: [{ problem: 'Finish close is greyed out', cause: 'A sale is still open', fix: 'Complete or cancel the open sale, then return to Daily close' }, { problem: '“Upload failed”', cause: 'No internet', fix: 'Connect to Wi-Fi and tap Retry upload' }], help: 'Email support@example.com with your shop name and the date of the close.' });
    },
    view: function (s) {
      return '<h3>Title</h3><div class="tt-grid">' + T.f(s, 'Product or process name', 'product', 'text', { maxlength: 100 }) + T.f(s, 'Company', 'company', 'text', { maxlength: 80 }) + T.f(s, 'Version', 'version', 'text', { maxlength: 20 }) + T.f(s, 'Date', 'date', 'date') + '</div>' +
        '<h3>About and safety</h3><div class="tt-grid">' + T.f(s, 'What this manual is for', 'about', 'area') + T.f(s, 'Who it is written for', 'reader', 'text', { maxlength: 160 }) + '</div>' + T.rows(s, 'notes', '1fr 3.5fr', [['Level', 'level', LEVEL.map(function (l) { return [l, l]; })], ['Hazard and how to avoid it', 'text', 'text', { wide: 1, maxlength: 400 }]], 'Add notice') +
        '<h3>Overview and set-up</h3>' + T.f(s, 'What the product does and its main parts', 'overview', 'area') + '<div class="tt-grid">' + T.f(s, 'What you need (one per line)', 'need', 'area') + T.f(s, 'Set-up steps (one per line)', 'setup', 'area') + '</div>' +
        '<h3>Tasks</h3><p class="tt-hint">One action per line, starting with a verb. End with the result the reader should see.</p>' + T.rows(s, 'tasks', '1fr 2.4fr', [['Task name', 'name', 'text', { wide: 1, maxlength: 100 }], ['Steps (one per line)', 'steps', 'area', { wide: 1 }]], 'Add task') +
        '<h3>Troubleshooting</h3>' + T.rows(s, 'fixes', '1fr 1fr 1.4fr', [['Problem', 'problem', 'text', { wide: 1 }], ['Likely cause', 'cause', 'text', { wide: 1 }], ['What to do', 'fix', 'text', { wide: 1 }]], 'Add problem') +
        '<h3>Care, specifications and help</h3><div class="tt-grid">' + T.f(s, 'Care and maintenance (one per line)', 'care', 'area') + T.f(s, 'Specifications (one per line)', 'specs', 'area') + T.f(s, 'Where to get help', 'help', 'area') + '</div><div data-out="sum"></div>';
    },
    outs: function (s) {
      var have = sections(s).map(function (x) { return x[0]; }), miss = ['Safety and important notices', 'How to use it', 'Troubleshooting', 'Help and support'].filter(function (x) { return have.indexOf(x) < 0; });
      return { sum: '<p class="tt-note">' + have.length + (have.length === 1 ? ' section' : ' sections') + ' filled in.' + (have.length && miss.length ? ' Most manuals also need: ' + miss.join(', ') + '.' : '') + '</p>' };
    },
    check: function (s) { return s.product && sections(s).length ? '' : 'Add the product name and at least one section before printing.'; },
    sheet: function (s) {
      var x = sections(s);
      return { page: 'margin:15mm', html: T.doc('<h3>' + (esc(s.product) || 'Product name') + '</h3><p><b>User manual</b>' + [s.version && 'Version ' + esc(s.version), T.date(s.date, 'long'), esc(s.company)].filter(Boolean).map(function (v) { return ' &middot; ' + v; }).join('') + '</p>' + (x.length > 1 ? '<h4>Contents</h4><ol>' + x.map(function (q) { return '<li>' + q[0] + '</li>'; }).join('') + '</ol>' : '') + x.map(function (q, i) { return '<h4>' + (i + 1) + '. ' + q[0] + '</h4>' + q[1]; }).join('')) };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

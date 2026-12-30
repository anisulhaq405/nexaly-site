/* Sinking funds: amount per payday for each goal, deposits, withdrawals and progress. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  function id(s) { return 'f' + (1 + s.funds.reduce(function (m, f) { return Math.max(m, +f.id.slice(1) || 0); }, 0)); }
  function fund(i, a) { a = a || []; return { id: i, name: a[0] || '', goal: a[1] || '', due: a[2] || '', start: a[3] || '' }; }
  function line(s) { return { date: '', fund: s.funds[0].id, kind: 'in', amount: '', note: '' }; }
  function periods(from, to, freq) {
    var d = T.days(from, to); if (d == null || d < 0) return 0;
    if (freq === 'week') return Math.max(1, Math.floor(d / 7));
    if (freq === 'two') return Math.max(1, Math.floor(d / 14));
    return Math.max(1, (+to.slice(0, 4) - +from.slice(0, 4)) * 12 + (+to.slice(5, 7) - +from.slice(5, 7)));
  }
  function calc(s, f, today) {
    var goal = num(f.goal) || 0, bal = num(f.start) || 0;
    s.log.forEach(function (l) { if (l.fund === f.id) bal += (num(l.amount) || 0) * (l.kind === 'out' ? -1 : 1); });
    bal = T.cents(bal);
    var left = T.cents(Math.max(0, goal - bal)), n = periods(today, f.due, s.freq);
    return { goal: goal, saved: bal, left: left, n: n, per: left && n ? Math.max(.01, T.cents(left / n)) : 0, pct: goal ? Math.max(0, Math.min(100, bal / goal * 100)) : 0,
      state: !goal ? 'none' : !left ? 'done' : T.ms(f.due) == null ? 'nodate' : T.days(today, f.due) < 0 ? 'past' : 'ok' };
  }
  function used(s) { return s.funds.filter(function (f) { return f.name || f.goal; }); }
  var EACH = { month: ['month', 'monthly'], two: ['2 weeks', 'every 2 weeks'], week: ['week', 'weekly'] };
  function note(x) { return x.state === 'done' ? '<span class="tt-ok">Goal reached</span>' : x.state === 'past' ? '<span class="tt-late">Due date passed</span>' : x.state === 'nodate' ? 'Add a due date' : ''; }
  T.tools['sinking-funds-tracker'] = {
    title: 'Track your sinking funds',
    lead: 'List each cost you are saving for with its due date. You get the amount to set aside every payday, and your balances update as you add deposits and withdrawals.',
    printLabel: 'Print my funds', calc: calc, periods: periods,
    defaults: function () { return { cur: '$', freq: 'month', funds: [fund('f1'), fund('f2'), fund('f3')], log: [] }; },
    shape: function () { return { cur: '$', freq: 'month', funds: [fund('f1')], log: [{ date: '', fund: '', kind: 'in', amount: '', note: '' }] }; },
    mayEmpty: ['log'],
    repair: function (s) { if (!EACH[s.freq]) s.freq = 'month'; var seen = {}; s.funds.forEach(function (f) { if (!/^f\d+$/.test(f.id) || seen[f.id]) f.id = id(s); seen[f.id] = 1; }); if (!s.funds.length) s.funds.push(fund('f1')); s.log = s.log.filter(function (l) { return seen[l.fund]; }); },
    blank: function (l, s) { if (l === 'funds') return fund(id(s)); var x = line(s); x.date = T.today(); return x; },
    removed: function (s, list) { if (list !== 'funds') return; var ok = s.funds.map(function (f) { return f.id; }); s.log = s.log.filter(function (l) { return ok.indexOf(l.fund) > -1; }); },
    example: function () {
      var s = this.defaults(), t = T.today();
      s.funds = [['Car insurance', '720', 7, '120'], ['Holiday gifts', '600', 11, ''], ['Summer vacation', '1500', 6, '300'], ['Pet vet visit', '300', 5, '']].map(function (f, i) { return fund('f' + (i + 1), [f[0], f[1], T.addMonths(t, f[2]), f[3]]); });
      s.log = [{ date: T.addDays(t, -14), fund: 'f1', kind: 'in', amount: '90', note: '' }, { date: T.addDays(t, -14), fund: 'f3', kind: 'in', amount: '200', note: 'Payday' }, { date: T.addDays(t, -3), fund: 'f4', kind: 'in', amount: '60', note: '' }]; return s;
    },
    view: function (s) {
      var opts = s.funds.map(function (f, i) { return [f.id, f.name || 'Fund ' + (i + 1)]; });
      return '<h3>1. Your funds</h3><div class="tt-grid">' + T.sel(s, 'You save', 'freq', [['month', 'Every month'], ['two', 'Every 2 weeks'], ['week', 'Every week']]) + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 4 }) + '</div>' +
        T.rows(s, 'funds', '2fr 1fr 1.1fr 1fr', [['Saving for', 'name', 'text', { wide: 1, maxlength: 50, 'data-r': 1 }], ['Goal', 'goal', 'number', { min: 0 }], ['Due date', 'due', 'date'], ['Saved before today', 'start', 'number', { min: 0 }]], 'Add fund') +
        '<div data-out="sum"></div><h3>2. Deposits and withdrawals</h3><div class="tt-bar">' + T.btn('Add this payday’s deposit for every fund', 'payday') + '</div>' +
        (s.log.length ? '' : '<p class="tt-hint">Nothing logged yet.</p>') +
        T.rows(s, 'log', '1.1fr 1.5fr 1fr .9fr 1.2fr', [['Date', 'date', 'date'], ['Fund', 'fund', opts], ['Type', 'kind', [['in', 'Deposit'], ['out', 'Withdrawal']]], ['Amount', 'amount', 'number', { min: 0 }], ['Note', 'note', 'text', { maxlength: 60 }]], 'Add one line');
    },
    outs: function (s) {
      var t = T.today(), list = used(s).map(function (f) { return [f, calc(s, f, t)]; }), per = 0, saved = 0, left = 0, c = s.cur, w = [];
      list.forEach(function (x) { per += x[1].per; saved += x[1].saved; left += x[1].left; if (x[1].saved < 0) w.push((x[0].name || 'A fund') + ' has more withdrawals than savings.'); });
      if (!list.length) return { sum: '<p class="tt-hint">Add a fund with a goal and a due date to see how much to save.</p>' };
      return { sum: T.stats([['to save ' + EACH[s.freq][1], T.money(per, c)], ['saved now', T.money(saved, c)], ['still needed', T.money(left, c)]]) + '<div class="tt-scroll">' + T.table(['Fund', 'Progress', 'Saved', 'Still needed', 'Per ' + EACH[s.freq][0]], list.map(function (x) {
        return [esc(x[0].name) || 'Fund', '<div class="tt-prog" role="img" aria-label="' + Math.round(x[1].pct) + '%"><i style="width:' + x[1].pct + '%"></i></div>' + Math.round(x[1].pct) + '%', esc(T.money(x[1].saved, c)), esc(T.money(x[1].left, c)), note(x[1]) || esc(T.money(x[1].per, c)) + '<br><span class="tt-hint">' + x[1].n + ' left</span>'];
      })) + '</div>' + T.warn(w) };
    },
    actions: { payday: function (s, _, api) {
      var t = T.today(), n = 0; used(s).forEach(function (f) { var x = calc(s, f, t); if (x.state === 'ok' && x.per) { s.log.push({ date: t, fund: f.id, kind: 'in', amount: String(x.per), note: 'Payday' }); n++; } });
      if (!n) { api.say('Add a goal and a future due date first.'); return false; } api.say(n + (n === 1 ? ' deposit added. ' : ' deposits added. ') + 'Remove any you did not make.');
    } },
    csv: function (s) { var by = {}; s.funds.forEach(function (f) { by[f.id] = f.name; }); return [['Date', 'Fund', 'Type', 'Amount', 'Note']].concat(s.funds.filter(function (f) { return num(f.start); }).map(function (f) { return ['', f.name, 'Starting balance', f.start, '']; }), s.log.map(function (l) { return [l.date, by[l.fund], l.kind === 'out' ? 'Withdrawal' : 'Deposit', l.kind === 'out' && num(l.amount) ? '-' + Math.abs(num(l.amount)) : l.amount, l.note]; })); },
    sheet: function (s) {
      var t = T.today(), c = s.cur, total = 0, by = {}, rows = used(s).map(function (f) { var x = calc(s, f, t); total += x.per; return [esc(f.name), esc(T.money(x.goal, c)), T.date(f.due), esc(T.money(x.saved, c)), '<div class="tt-prog"><i style="width:' + x.pct + '%"></i></div>' + Math.round(x.pct) + '%', note(x) || esc(T.money(x.per, c))]; });
      s.funds.forEach(function (f) { by[f.id] = f.name; }); while (rows.length < 6) rows.push(['&nbsp;', '', '', '', '', '']);
      var log = s.log.map(function (l) { return [T.date(l.date), esc(by[l.fund]), l.kind === 'out' ? 'Withdrawal' : 'Deposit', l.amount ? esc(T.money(num(l.amount), c)) : '', esc(l.note)]; }); for (var i = 0; i < 6; i++) log.push(['&nbsp;', '', '', '', '']);
      return { page: 'margin:11mm', html: T.doc('<h3>Sinking funds</h3><p>' + T.date(t, 'long') + ' &middot; Set aside ' + EACH[s.freq][1] + ': <b>' + esc(T.money(total, c)) + '</b></p>' + T.table(['Saving for', 'Goal', 'Due', 'Saved', 'Progress', 'Per ' + EACH[s.freq][0]], rows) + '<h4>Deposits and withdrawals</h4>' + T.table(['Date', 'Fund', 'Type', 'Amount', 'Note'], log)) };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

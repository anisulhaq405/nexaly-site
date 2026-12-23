/* 52-week savings challenge: pick a version, tick weeks, see the total and what is due. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var TYPES = [['classic', 'Classic: $1 up to $52'], ['reverse', 'Reverse: $52 down to $1'], ['step', 'Bigger steps (for example $5, $10, $15)'], ['fixed', 'Same amount every week'], ['goal', 'Reach a goal amount in 52 weeks'], ['pick', 'Pick any box from $1 to $52']];
  function amounts(s) {
    var out = [], i, step = Math.max(0, num(s.step) || 0), goal = Math.round(Math.max(0, num(s.goal) || 0) * 100);
    for (i = 1; i <= 52; i++) out.push(s.type === 'reverse' ? 53 - i : s.type === 'step' ? T.cents(i * step) : s.type === 'fixed' ? T.cents(Math.max(0, num(s.fixed) || 0)) :
      s.type === 'goal' ? (Math.floor(goal * i / 52) - Math.floor(goal * (i - 1) / 52)) / 100 : i);
    return out;
  }
  function status(s, today) {
    var a = amounts(s), total = 0, saved = 0, due = 0, weeks = 0, past = 0;
    a.forEach(function (x, i) { total += x; if (s.done[i]) saved += x; });
    var gone = T.days(s.start, today), now = gone == null ? 0 : gone < 0 ? 0 : Math.min(53, Math.floor(gone / 7) + 1);
    // A week counts as behind only after it has ended. Pick-a-box has no order, so compare the number of boxes.
    for (var i = 0; i < Math.min(52, now - 1); i++) { past++; if (!s.done[i]) { due += a[i]; weeks++; } }
    if (s.type === 'pick') { weeks = Math.max(0, past - s.done.filter(Boolean).length); due = 0; }
    return { amounts: a, total: T.cents(total), saved: T.cents(saved), left: T.cents(total - saved), now: now, behind: weeks, due: T.cents(due), ticked: s.done.filter(Boolean).length };
  }
  function none() { var d = []; while (d.length < 52) d.push(false); return d; }
  T.tools['52-week-savings-challenge-printable'] = {
    title: 'Track your 52-week savings challenge',
    lead: 'Choose a version and a start date, then press each week as you save. You see your total, what is left and any weeks you still have to catch up.',
    printLabel: 'Print my chart', amounts: amounts, status: status,
    defaults: function () { return { type: 'classic', start: '2027-01-01', name: '', cur: '$', step: '5', fixed: '20', goal: '1000', done: none() }; },
    shape: function () { var d = this.defaults(); d.done = [false]; return d; },
    repair: function (s) { if (!TYPES.some(function (t) { return t[0] === s.type; })) s.type = 'classic'; s.done = s.done.concat(none()).slice(0, 52); s.cur = s.cur.slice(0, 4); },
    example: function () { var s = this.defaults(); s.type = 'reverse'; s.name = 'Emergency fund'; s.start = T.addDays(T.today(), -45); s.done = none().map(function (_, i) { return i < 5; }); return s; },
    view: function (s) {
      return '<div class="tt-grid">' + T.sel(s, 'Version', 'type', TYPES, { 'data-r': 1 }) + T.f(s, 'Start date (week 1)', 'start', 'date', { 'data-r': 1 }) + T.f(s, 'Saving for', 'name', 'text', { maxlength: 50 }) + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 4, 'data-r': 1 }) +
        (s.type === 'step' ? T.f(s, 'Weekly step', 'step', 'number', { min: 0, 'data-r': 1 }) : s.type === 'fixed' ? T.f(s, 'Amount each week', 'fixed', 'number', { min: 0, 'data-r': 1 }) : s.type === 'goal' ? T.f(s, 'Goal amount', 'goal', 'number', { min: 0, 'data-r': 1 }) : '') + '</div><div data-out="sum"></div>' +
        '<h3>' + (s.type === 'pick' ? 'Press a box when you have saved that amount' : 'Press a week when you have saved it') + '</h3><div style="display:grid;gap:7px;grid-template-columns:repeat(auto-fill,minmax(104px,1fr))">' +
        amounts(s).map(function (a, i) {
          var m = T.money(a, s.cur, true), d = s.type === 'pick' ? '' : T.date(T.addDays(s.start, i * 7), 'short');
          return '<button type="button" data-a="week:' + i + '" aria-pressed="' + !!s.done[i] + '" aria-label="' + esc((s.type === 'pick' ? 'Box ' : 'Week ' + (i + 1) + ', ' + d + ', ') + m) + '" style="padding:7px 4px">' + (s.done[i] ? '&#10003; ' : '') + esc(m) + (s.type === 'pick' ? '' : '<br><span style="font-size:12px;font-weight:400">Wk ' + (i + 1) + (d ? ' &middot; ' + d : '') + '</span>') + '</button>';
        }).join('') + '</div>';
    },
    outs: function (s) {
      var x = status(s, T.today()), c = s.cur, next = '';
      if (T.ms(s.start) == null) next = 'Add a start date to see which week you are in.';
      else if (x.ticked === 52) next = 'You finished the challenge. Well done!';
      else if (x.now === 0) next = 'Your challenge starts on ' + T.date(s.start, 'long') + '.';
      else if (x.now > 52) next = 'The 52 weeks are over. ' + (52 - x.ticked) + ' still open: ' + T.money(x.left, c) + '.';
      else if (s.type === 'pick') next = 'This is week ' + x.now + '. ' + (x.behind ? 'You are ' + x.behind + (x.behind === 1 ? ' box' : ' boxes') + ' behind. Start with the smallest open amounts.' : 'You are on track.');
      else next = 'This is week ' + x.now + ': ' + (s.done[x.now - 1] ? 'already saved.' : 'save ' + T.money(x.amounts[x.now - 1], c) + '.') + (x.behind ? ' You also have ' + x.behind + ' earlier ' + (x.behind === 1 ? 'week' : 'weeks') + ' to catch up: ' + T.money(x.due, c) + '.' : ' No earlier weeks are missing.');
      return { sum: T.stats([['saved so far', T.money(x.saved, c)], ['left to save', T.money(x.left, c)], ['total at the end', T.money(x.total, c)], ['weeks done', x.ticked + ' of 52']]) + '<div class="tt-prog" role="img" aria-label="' + (x.total ? Math.round(x.saved / x.total * 100) : 0) + '% saved"><i style="width:' + (x.total ? x.saved / x.total * 100 : 0) + '%"></i></div><p class="tt-note">' + esc(next) + '</p>' };
    },
    actions: { week: function (s, i) { s.done[+i] = !s.done[+i]; } },
    csv: function (s) { var run = 0; return [['Week', 'Date', 'Amount', 'Running total', 'Saved']].concat(amounts(s).map(function (a, i) { run += a; return [i + 1, s.type === 'pick' ? '' : T.addDays(s.start, i * 7), a.toFixed(2), run.toFixed(2), s.done[i] ? 'Yes' : '']; })); },
    sheet: function (s) {
      var a = amounts(s), run = 0, x = status(s, T.today()), cells = a.map(function (v, i) { run += v; return [i + 1, s.type === 'pick' ? '' : T.date(T.addDays(s.start, i * 7), 'short'), esc(T.money(v, s.cur, true)), esc(T.money(run, s.cur, true)), s.done[i] ? '&#10003;' : '&#9744;']; });
      var body = s.type === 'pick' ? '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px">' + a.map(function (v, i) { return '<div style="border:1px solid #7f9691;border-radius:6px;text-align:center;padding:13px 2px;font-size:16px;font-weight:700;' + (s.done[i] ? 'background:#cfe5dd' : '') + '">' + (s.done[i] ? '&#10003; ' : '') + esc(T.money(v, s.cur, true)) + '</div>'; }).join('') + '</div>' :
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">' + [cells.slice(0, 26), cells.slice(26)].map(function (p) { return T.table(['Wk', 'Date', 'Save', 'Total', 'Done'], p); }).join('') + '</div>';
      return { page: 'margin:9mm', html: T.doc('<h3>52-week savings challenge</h3><p>' + (s.name ? 'Saving for: <b>' + esc(s.name) + '</b> &middot; ' : '') + 'Total: <b>' + esc(T.money(x.total, s.cur)) + '</b> &middot; Saved so far: <b>' + esc(T.money(x.saved, s.cur)) + '</b></p>' + body) };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

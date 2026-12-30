/* Wheel of life: scores become a wheel chart, with the lowest areas and the change at the next review. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var COLORS = ['#2f6f6a', '#d98b6a', '#4f8fb0', '#c9a24a', '#7d6a9c', '#6f9a6a', '#b4632f', '#3f5f8a', '#a35f7c', '#6b7f86', '#8a8a3f', '#4a8f8a'];
  function area(n) { return { name: n || '', now: '', why: '', next: '', later: '' }; }
  function score(v) { var n = num(v); return n == null || n < 1 || n > 10 ? null : n; }
  function used(s) { return s.areas.filter(function (a) { return a.name.trim(); }).slice(0, 12); }
  function result(s) {
    var a = used(s), now = a.filter(function (x) { return score(x.now) != null; }), both = now.filter(function (x) { return score(x.later) != null; });
    function mean(l, k) { return l.length ? l.reduce(function (t, x) { return t + score(x[k]); }, 0) / l.length : null; }
    var low = now.length ? Math.min.apply(null, now.map(function (x) { return score(x.now); })) : null;
    return { rated: now.length, total: a.length, average: mean(now, 'now'), low: now.filter(function (x) { return score(x.now) === low; }), lowScore: low, both: both.length, change: both.length ? mean(both, 'later') - mean(both, 'now') : null };
  }
  function wheel(s) {
    var a = used(s), n = a.length; if (n < 3) return '';
    var out = '', R = 15, c = 250, r = 15 * 10; // 15 units per point
    function pt(rad, ang) { return (c + rad * Math.sin(ang)).toFixed(1) + ' ' + (200 - rad * Math.cos(ang)).toFixed(1); }
    function slice(v, i) { var x = i * 2 * Math.PI / n, y = (i + 1) * 2 * Math.PI / n; return 'M' + c + ' 200L' + pt(v * R, x) + 'A' + v * R + ' ' + v * R + ' 0 0 1 ' + pt(v * R, y) + 'Z'; }
    a.forEach(function (x, i) { var v = score(x.now), l = score(x.later); if (v) out += '<path d="' + slice(v, i) + '" fill="' + COLORS[i] + '" fill-opacity=".8"/>'; if (l) out += '<path d="' + slice(l, i) + '" fill="none" stroke="#16252c" stroke-width="2" stroke-dasharray="5 4"/>'; });
    for (var k = 2; k <= 10; k += 2) out += '<circle cx="' + c + '" cy="200" r="' + k * R + '" fill="none" stroke="#8fa39f" stroke-width=".7"/><text x="' + (c + 3) + '" y="' + (200 - k * R + 9) + '" font-size="8" fill="#16252c">' + k + '</text>';
    a.forEach(function (x, i) {
      var m = (i + .5) * 2 * Math.PI / n, p = pt(r + 14, m).split(' '), side = Math.sin(m), v = score(x.now), name = x.name.length > 20 ? x.name.slice(0, 19) + '…' : x.name;
      out += '<path d="M' + c + ' 200L' + pt(r, i * 2 * Math.PI / n) + '" stroke="#8fa39f" stroke-width=".7"/><text x="' + p[0] + '" y="' + (+p[1] + 4) + '" font-size="12" font-weight="600" fill="#16252c" text-anchor="' + (Math.abs(side) < .2 ? 'middle' : side > 0 ? 'start' : 'end') + '">' + esc(name) + (v ? ' ' + v : '') + '</text>';
    });
    return '<svg viewBox="0 0 500 400" role="img" aria-label="Wheel of life: ' + esc(a.map(function (x) { return x.name + ' ' + (score(x.now) || 'not rated'); }).join(', ')) + '" style="display:block;width:100%;max-width:560px;margin:8px auto;background:#fff">' + out + '</svg>';
  }
  function signed(n) { return (n > 0 ? '+' : '') + n.toFixed(1); }
  T.tools['wheel-of-life-worksheet'] = {
    title: 'Draw your wheel of life', lead: 'Score each area from 1 to 10 and the wheel is drawn for you. Add a second score at your next review to see what changed.',
    printLabel: 'Print my wheel', result: result,
    defaults: function () { return { date: '', review: '', areas: ['Health', 'Work', 'Money', 'Family', 'Friends', 'Rest and fun', 'Learning', 'Home'].map(area) }; },
    shape: function () { return { date: '', review: '', areas: [area()] }; }, blank: function () { return area(); },
    repair: function (s) { if (!s.areas.length) s.areas.push(area()); },
    example: function () { var s = this.defaults(); s.date = '2026-12-01'; s.review = '2027-03-01'; s.areas = [['Work', '7', 'Projects finish, but handoffs run late', 'Send the handoff checklist before Friday', '8'], ['Rest', '4', 'No reliable evening break', 'Block half an hour on Tuesday', '6'], ['Relationships', '8', 'Regular time with family', 'Keep the Thursday dinner slot', '8'], ['Health', '6', 'Walks twice a week', 'Add one Saturday walk', '7'], ['Money', '5', 'No buffer for repairs', 'Move $25 every payday', '6']].map(function (a) { return { name: a[0], now: a[1], why: a[2], next: a[3], later: a[4] }; }); return s; },
    view: function (s) {
      var n = { min: 1, max: 10, step: 1 };
      return '<div class="tt-grid">' + T.f(s, 'Date of this rating', 'date', 'date') + T.f(s, 'Next review', 'review', 'date') + '</div>' +
        T.rows(s, 'areas', '1.2fr .7fr 1.6fr 1.6fr .8fr', [['Area', 'name', 'text', { wide: 1, maxlength: 40 }], ['Score 1–10', 'now', 'number', n], ['Reason', 'why', 'text', { wide: 1, maxlength: 160 }], ['One next action', 'next', 'text', { wide: 1, maxlength: 160 }], ['Score at review', 'later', 'number', n]], 'Add area') + '<div data-out="wheel"></div>';
    },
    outs: function (s) {
      var r = result(s), w = [];
      s.areas.forEach(function (a) { if ((a.now !== '' && score(a.now) == null) || (a.later !== '' && score(a.later) == null)) w.push((a.name || 'An area') + ': use a score from 1 to 10.'); });
      if (s.areas.filter(function (a) { return a.name.trim(); }).length > 12) w.push('The wheel shows the first 12 areas.');
      return { wheel: wheel(s) + (r.rated ? T.stats([['average score', r.average.toFixed(1)], ['areas rated', r.rated + ' of ' + r.total]].concat(r.both ? [['average change at review', signed(r.change)]] : [])) + '<p class="tt-note">Lowest score (' + r.lowScore + '): <b>' + r.low.map(function (a) { return esc(a.name); }).join(', ') + '</b>. A low score matters most in an area you want to change, so choose one action there first.' + (r.both ? ' The dashed line shows your review scores.' : '') + '</p>' : '<p class="tt-hint">Enter your first score to start the wheel.</p>') + T.warn(w) };
    },
    csv: function (s) { return [['Area', 'Score', 'Reason', 'Next action', 'Score at review']].concat(s.areas.map(function (a) { return [a.name, a.now, a.why, a.next, a.later]; })); },
    sheet: function (s) { return { page: 'margin:12mm', html: T.doc('<h3>Wheel of life</h3><p>Rated: <b>' + (T.date(s.date) || '____________') + '</b> &middot; Next review: <b>' + (T.date(s.review) || '____________') + '</b></p>' + wheel(s) + T.table(['Area', 'Score', 'Reason', 'Next action', 'Review score'], used(s).map(function (a) { return ['<b>' + esc(a.name) + '</b>', esc(a.now) || '&nbsp;', esc(a.why), esc(a.next), esc(a.later)]; }))) }; }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

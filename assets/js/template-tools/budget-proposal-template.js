/* Budget proposal builder: line totals, category summary, contingency and total request. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var CATS = ['Personnel', 'Equipment', 'Materials', 'Software', 'Marketing', 'Travel', 'Insurance', 'Facilities', 'Professional services', 'Other'];
  function blank() { return { cat: 'Personnel', item: '', qty: '1', unit: '', times: '1', why: '' }; }
  function lineTotal(l) { return T.cents((num(l.qty) || 0) * (num(l.unit) || 0) * (l.times === '' ? 1 : num(l.times) || 0)); }
  function calc(s) {
    var by = {}, sub = 0; s.lines.forEach(function (l) { var t = lineTotal(l); sub += t; if (t) by[l.cat] = T.cents((by[l.cat] || 0) + t); });
    sub = T.cents(sub); var c = T.cents(sub * Math.max(0, num(s.cont) || 0) / 100);
    return { sub: sub, cont: c, total: T.cents(sub + c), by: by };
  }
  var TEXT = [['Project title', 'title'], ['Prepared by', 'by'], ['Submitted to', 'to'], ['Date', 'date', 'date'], ['Project period', 'period']];
  T.tools['budget-proposal-template'] = {
    title: 'Write your budget proposal',
    lead: 'Fill in the purpose and your costs. Line totals, contingency, the category summary and the total request add up as you type, and the finished proposal is ready to print or save as PDF.',
    printLabel: 'Print the proposal', calc: calc, lineTotal: lineTotal,
    defaults: function () { return { title: '', by: '', to: '', date: '', period: '', cur: '$', purpose: '', result: '', cont: '10', contWhy: '', when: '', lines: [blank(), blank(), blank()] }; },
    shape: function () { var d = this.defaults(); d.lines = [blank()]; return d; },
    repair: function (s) { if (!s.lines.length) s.lines.push(blank()); s.lines.forEach(function (l) { if (CATS.indexOf(l.cat) < 0) l.cat = 'Other'; }); },
    blank: blank,
    example: function () {
      return Object.assign(this.defaults(), { title: 'Local delivery pilot', by: 'Corner Bakery (fictional)', to: 'Business banking team', date: '2026-12-15', period: 'January 4 to July 2, 2027 (26 weeks)', purpose: 'Test local delivery for 26 weeks with a part-time driver and a cargo e-bike.', result: '40 delivery orders a week by week 8, at an average of $32 per order.', contWhy: 'Fuel and repairs vary.', when: 'Month 1: e-bike, boxes and first wages. Months 2 to 6: wages and app.',
        lines: [['Personnel', 'Part-time delivery driver', '20', '18', '26', '20 hours a week at $18'], ['Personnel', 'Owner coordination time', '3', '25', '26', '3 hours a week at $25'], ['Equipment', 'Used cargo e-bike', '1', '3200', '1', 'Dealer quote'], ['Equipment', 'Insulated delivery boxes', '4', '85', '1', 'Supplier price list']].map(function (l) { return { cat: l[0], item: l[1], qty: l[2], unit: l[3], times: l[4], why: l[5] }; }) });
    },
    view: function (s) {
      return '<h3>1. The project</h3><div class="tt-grid">' + TEXT.map(function (f) { return T.f(s, f[0], f[1], f[2] || 'text', { maxlength: 120 }); }).join('') + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 4 }) + '</div><div class="tt-grid">' + T.f(s, 'Purpose: what the money is for', 'purpose', 'area') + T.f(s, 'Expected result, with a number', 'result', 'area') + '</div>' +
        '<h3>2. Costs</h3><p class="tt-hint">Line total = quantity × unit cost × number of times. For 20 hours a week at $18 for 26 weeks, enter 20, 18 and 26.</p>' +
        T.rows(s, 'lines', '1.2fr 1.7fr .7fr .9fr .7fr 1.5fr', [['Category', 'cat', CATS.map(function (c) { return [c, c]; })], ['Cost', 'item', 'text', { wide: 1, maxlength: 80 }], ['Quantity', 'qty', 'number', { min: 0 }], ['Unit cost', 'unit', 'number', { min: 0 }], ['Times', 'times', 'number', { min: 0 }], ['Why, or quote', 'why', 'text', { maxlength: 120 }]], 'Add cost') +
        '<h3>3. Contingency and timing</h3><div class="tt-grid">' + T.f(s, 'Contingency %', 'cont', 'number', { min: 0, max: 100 }) + T.f(s, 'Why this contingency', 'contWhy', 'text', { maxlength: 160 }) + '</div>' + T.f(s, 'When the money is needed', 'when', 'area') + '<h3>Total request</h3><div data-out="sum"></div>';
    },
    outs: function (s) {
      var c = calc(s), m = function (n) { return T.money(n, s.cur); }, w = s.lines.filter(function (l) { return l.item && !lineTotal(l); }).map(function (l) { return l.item + ' has no cost yet.'; });
      return { sum: T.stats([['costs', m(c.sub)], ['contingency', m(c.cont)], ['total request', m(c.total)]]) + (c.sub ? '<div class="tt-scroll">' + T.table(['Category', 'Amount', 'Share of costs'], Object.keys(c.by).map(function (k) { return [esc(k), esc(m(c.by[k])), Math.round(c.by[k] / c.sub * 100) + '%']; })) + '</div>' : '') + T.warn(w) };
    },
    csv: function (s) { var c = calc(s); return [['Category', 'Cost', 'Quantity', 'Unit cost', 'Times', 'Total', 'Why']].concat(s.lines.map(function (l) { return [l.cat, l.item, l.qty, l.unit, l.times, lineTotal(l).toFixed(2), l.why]; }), [['', 'Subtotal', '', '', '', c.sub.toFixed(2), ''], ['', 'Contingency', '', '', '', c.cont.toFixed(2), s.contWhy], ['', 'Total request', '', '', '', c.total.toFixed(2), '']]); },
    check: function (s) { return calc(s).sub ? '' : 'Add at least one cost before printing.'; },
    sheet: function (s) {
      var c = calc(s), m = function (n) { return esc(T.money(n, s.cur)); }, p = function (h, t) { return t ? '<h4>' + h + '</h4><p>' + esc(t) + '</p>' : ''; };
      return { page: 'margin:13mm', html: T.doc('<h3>Budget proposal' + (s.title ? ': ' + esc(s.title) : '') + '</h3><table><tbody>' + TEXT.slice(1).filter(function (f) { return s[f[1]]; }).map(function (f) { return '<tr><th scope="row" style="width:30%">' + f[0] + '</th><td>' + (f[2] ? T.date(s[f[1]], 'long') : esc(s[f[1]])) + '</td></tr>'; }).join('') + '<tr><th scope="row" style="width:30%">Total request</th><td><b style="font-size:17px">' + m(c.total) + '</b></td></tr></tbody></table>' + p('Purpose', s.purpose) + p('Expected result', s.result) +
        '<h4>Costs</h4>' + T.table(['Category', 'Cost', 'Calculation', 'Why', 'Total'], s.lines.filter(function (l) { return l.item || lineTotal(l); }).map(function (l) { return [esc(l.cat), esc(l.item), esc(l.qty) + ' &times; ' + m(num(l.unit)) + (l.times !== '' && num(l.times) !== 1 ? ' &times; ' + esc(l.times) : ''), esc(l.why), m(lineTotal(l))]; }), [4]) +
        '<div class="keep"><h4>Summary</h4>' + T.table(['Category', 'Amount'], Object.keys(c.by).map(function (k) { return [esc(k), m(c.by[k])]; }).concat([['Contingency (' + (num(s.cont) || 0) + '%)' + (s.contWhy ? ': ' + esc(s.contWhy) : ''), m(c.cont)], ['<b>Total request</b>', '<b>' + m(c.total) + '</b>']]), [1]) + '</div>' + p('When the money is needed', s.when) + '<div class="keep"><h4>Approval</h4><p>Approved by: ______________________________ &nbsp; Date: ______________</p></div>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

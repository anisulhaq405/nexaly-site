/* Car maintenance log: service history, what is due next, and running costs. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  function plan(a) { a = a || []; return { service: a[0] || '', miles: a[1] || '', months: a[2] || '', lastDate: '', lastMi: '' }; }
  function entry() { return { date: '', mi: '', service: '', cost: '', shop: '' }; }
  function same(a, b) { return a.trim().toLowerCase() === b.trim().toLowerCase(); }
  function odometer(s) { return s.log.reduce(function (m, e) { var v = num(e.mi); return v != null && v > m ? v : m; }, num(s.odo) || 0); }
  /* The newest log line with the same service name wins over the "last done" boxes when it is newer. */
  function last(s, p) {
    var best = { date: T.ms(p.lastDate) == null ? '' : p.lastDate, mi: num(p.lastMi) };
    s.log.forEach(function (e) {
      if (!p.service.trim() || !same(e.service, p.service)) return;
      var d = T.ms(e.date) == null ? '' : e.date, m = num(e.mi);
      if (d && best.date ? d >= best.date : m != null && best.mi != null ? m >= best.mi : (d || m != null)) best = { date: d || best.date, mi: m == null ? best.mi : m };
    });
    return best;
  }
  function due(s, p, today) {
    var l = last(s, p), iv = num(p.miles), mo = num(p.months), odo = odometer(s), r = { last: l, mi: null, date: '', left: null, days: null, state: 'none' };
    if (iv > 0 && l.mi != null) { r.mi = l.mi + iv; r.left = odo ? r.mi - odo : null; }
    if (mo > 0 && l.date) { r.date = T.addMonths(l.date, Math.round(mo)); r.days = T.days(today, r.date); }
    if (r.mi == null && !r.date) return r;
    var soonMi = s.unit === 'km' ? 800 : 500;
    r.state = (r.left != null && r.left < 0) || (r.days != null && r.days < 0) ? 'late' : (r.left != null && r.left <= soonMi) || (r.days != null && r.days <= 30) ? 'soon' : 'ok';
    return r;
  }
  function costs(s, today) {
    var all = 0, year = 0, from = T.addMonths(today, -12), mi = [];
    s.log.forEach(function (e) { var c = num(e.cost) || 0; all += c; if (e.date && e.date > from && e.date <= today) year += c; if (num(e.mi) != null) mi.push(num(e.mi)); });
    var span = mi.length > 1 ? Math.max.apply(null, mi) - Math.min.apply(null, mi) : 0;
    return { all: T.cents(all), year: T.cents(year), per: span >= 500 ? all / span : null };
  }
  var LABEL = { late: ['tt-late', 'Overdue'], soon: ['tt-soon', 'Due soon'], ok: ['tt-ok', 'OK'], none: ['', 'Add when it was last done'] };
  function rowsDue(s, today) {
    return s.plan.filter(function (p) { return p.service.trim(); }).map(function (p) {
      var d = due(s, p, today), l = LABEL[d.state];
      return { d: d, cells: [esc(p.service), [d.last.date ? T.date(d.last.date) : '', d.last.mi != null ? T.int(d.last.mi) + ' ' + esc(s.unit) : ''].filter(Boolean).join('<br>') || '&mdash;', [d.mi != null ? T.int(d.mi) + ' ' + esc(s.unit) : '', d.date ? T.date(d.date) : ''].filter(Boolean).join('<br>or ') || '&mdash;', '<span class="' + l[0] + '">' + l[1] + '</span>'] };
    });
  }
  T.tools['car-maintenance-log-printable'] = {
    title: 'Log your car maintenance and see what is due',
    lead: 'Add your mileage and past services. The log works out the next due mileage and date for each job, marks what is overdue and adds up what you have spent.',
    printLabel: 'Print my log', due: due, costs: costs, odometer: odometer,
    defaults: function () {
      return { car: '', vin: '', oil: '', tire: '', odo: '', unit: 'miles', cur: '$', plan: [['Oil and filter change', '5000', '6'], ['Tire rotation', '5000', '6'], ['Engine air filter', '15000', ''], ['Cabin air filter', '15000', '12'], ['Brake fluid', '', '24'], ['Wiper blades', '', '12']].map(plan), log: [entry()] };
    },
    shape: function () { var d = this.defaults(); d.plan = [plan()]; d.log = [entry()]; return d; },
    repair: function (s) { if (s.unit !== 'km') s.unit = 'miles'; if (!s.plan.length) s.plan.push(plan()); if (!s.log.length) s.log.push(entry()); },
    blank: function (l) { if (l === 'plan') return plan(); var e = entry(); if (typeof document !== 'undefined') e.date = T.today(); return e; },
    example: function () {
      var s = this.defaults(), t = T.today(); s.car = '2019 Honda CR-V'; s.oil = '0W-20 synthetic, 3.7 qt'; s.tire = '235/60R18'; s.odo = '48250';
      s.log = [[-400, '38100', 'Oil and filter change', '62', 'Main St Auto'], [-400, '38100', 'Tire rotation', '25', 'Main St Auto'], [-210, '43200', 'Oil and filter change', '64.50', 'Main St Auto'], [-205, '43350', 'Cabin air filter', '18.99', 'Did it myself'], [-20, '47900', 'Tire rotation', '25', 'Main St Auto']].map(function (e) { return { date: T.addDays(t, e[0]), mi: e[1], service: e[2], cost: e[3], shop: e[4] }; });
      return s;
    },
    view: function (s) {
      return '<h3>1. Your vehicle</h3><div class="tt-grid">' + T.f(s, 'Year, make and model', 'car', 'text', { maxlength: 60 }) + T.f(s, 'Mileage now', 'odo', 'number', { min: 0 }) + T.sel(s, 'Distance in', 'unit', [['miles', 'Miles'], ['km', 'Kilometers']]) + T.f(s, 'Oil type and amount', 'oil', 'text', { maxlength: 40 }) + T.f(s, 'Tire size', 'tire', 'text', { maxlength: 30 }) + T.f(s, 'VIN or plate (optional)', 'vin', 'text', { maxlength: 30 }) + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 4 }) + '</div>' +
        '<h3>2. Services done</h3><p class="tt-hint">Use the same service name as in your schedule, and the next due date updates by itself.</p><datalist id="tt-services">' + s.plan.map(function (p) { return '<option value="' + esc(p.service) + '">'; }).join('') + '</datalist>' +
        T.rows(s, 'log', '1.1fr .9fr 1.7fr .8fr 1.3fr', [['Date', 'date', 'date'], ['Mileage', 'mi', 'number', { min: 0 }], ['Service', 'service', 'text', { list: 'tt-services', wide: 1, maxlength: 80 }], ['Cost', 'cost', 'number', { min: 0 }], ['Shop or notes', 'shop', 'text', { maxlength: 80 }]], 'Add service') +
        '<h3>3. Your schedule</h3><p class="tt-hint">These intervals are only a starting point. Replace them with the ones in your owner’s manual. Fill in “last done” for jobs that are not in the list above.</p>' +
        T.rows(s, 'plan', '1.7fr .9fr .9fr 1.1fr 1fr', [['Service', 'service', 'text', { wide: 1, maxlength: 60 }], ['Every (distance)', 'miles', 'number', { min: 0 }], ['Every (months)', 'months', 'number', { min: 0 }], ['Last done, date', 'lastDate', 'date'], ['Last done, mileage', 'lastMi', 'number', { min: 0 }]], 'Add to schedule') +
        '<h3>What is due</h3><div data-out="due"></div>';
    },
    outs: function (s) {
      var t = T.today(), r = rowsDue(s, t), c = costs(s, t), n = function (k) { return r.filter(function (x) { return x.d.state === k; }).length; }, w = [], odo = odometer(s);
      if (num(s.odo) != null && odo > num(s.odo)) w.push('A service in your list has a higher mileage than “Mileage now”, so ' + T.int(odo) + ' is used.');
      return { due: T.stats([['overdue', n('late')], ['due soon', n('soon')], ['spent in the last 12 months', T.money(c.year, s.cur)], ['spent in total', T.money(c.all, s.cur)]].concat(c.per == null ? [] : [['maintenance cost per ' + (s.unit === 'km' ? 'km' : 'mile'), T.money(c.per, s.cur)]])) + '<div class="tt-scroll">' + T.table(['Service', 'Last done', 'Next due', 'Status'], r.map(function (x) { return x.cells; })) + '</div>' + T.warn(w) };
    },
    csv: function (s) { return [['Date', 'Mileage (' + s.unit + ')', 'Service', 'Cost', 'Shop or notes']].concat(s.log.map(function (e) { return [e.date, e.mi, e.service, e.cost, e.shop]; })); },
    sheet: function (s) {
      var t = T.today(), rows = s.log.filter(function (e) { return e.service || e.date || e.mi; }).slice().sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; }).map(function (e) { return [T.date(e.date), num(e.mi) == null ? '' : T.int(num(e.mi)), esc(e.service), e.cost ? esc(T.money(num(e.cost), s.cur)) : '', esc(e.shop)]; });
      for (var i = 0; i < 8; i++) rows.push(['&nbsp;', '', '', '', '']);
      return { page: 'margin:11mm', html: T.doc('<h3>Car maintenance log</h3><p><b>' + (esc(s.car) || '______________________') + '</b>' + (s.vin ? ' &middot; ' + esc(s.vin) : '') + '</p><p>' + ['Mileage: ' + (odometer(s) ? T.int(odometer(s)) + ' ' + esc(s.unit) : '________'), s.oil && 'Oil: ' + esc(s.oil), s.tire && 'Tires: ' + esc(s.tire), 'Printed ' + T.date(t)].filter(Boolean).join(' &middot; ') + '</p><h4>Next due</h4>' + T.table(['Service', 'Last done', 'Next due', 'Status'], rowsDue(s, t).map(function (x) { return x.cells; })) + '<h4>Service history</h4>' + T.table(['Date', 'Mileage', 'Service', 'Cost', 'Shop or notes'], rows) + '<p>Total spent: <b>' + esc(T.money(costs(s, t).all, s.cur)) + '</b></p>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

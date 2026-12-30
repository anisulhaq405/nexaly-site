/* 2027 calendar maker shared by the yearly and the 2, 3 and 6 month pages: add your own dates, then print. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var COLORS = [['#1f6f63', 'Green'], ['#2f5f9e', 'Blue'], ['#b4532f', 'Orange'], ['#8a3f78', 'Purple'], ['#a32d20', 'Red']];
  function nth(y, m, dow, n) { // n-th weekday of a month, or the last one when n is -1
    var first = T.iso(y, m, 1);
    if (n > 0) return T.addDays(first, (dow - T.dow(first) + 7) % 7 + (n - 1) * 7);
    var last = T.addDays(T.addMonths(first, 1), -1); return T.addDays(last, -((T.dow(last) - dow + 7) % 7));
  }
  function holidays(y) {
    var h = {};
    [[T.iso(y, 1, 1), 'New Year’s Day'], [nth(y, 1, 1, 3), 'Martin Luther King Jr. Day'], [nth(y, 2, 1, 3), 'Washington’s Birthday'], [nth(y, 5, 1, -1), 'Memorial Day'], [T.iso(y, 6, 19), 'Juneteenth'], [T.iso(y, 7, 4), 'Independence Day'], [nth(y, 9, 1, 1), 'Labor Day'], [nth(y, 10, 1, 2), 'Columbus Day'], [T.iso(y, 11, 11), 'Veterans Day'], [nth(y, 11, 4, 4), 'Thanksgiving Day'], [T.iso(y, 12, 25), 'Christmas Day']].forEach(function (x) { h[x[0]] = x[1]; });
    return h;
  }
  function event() { return { date: '', end: '', text: '', color: COLORS[0][0], repeat: 'no' }; }
  function hits(e, day) {
    if (T.ms(e.date) == null || !e.text.trim()) return false;
    var span = T.ms(e.end) != null && e.end > e.date ? T.days(e.date, e.end) : 0, from = T.days(e.date, day);
    if (from < 0) return false;
    if (e.repeat === 'week') return from % 7 <= Math.min(6, span);
    if (e.repeat === 'two') return from % 14 <= Math.min(13, span);
    if (e.repeat === 'month') { // the same date each month; short months use their last day
      var k = (+day.slice(0, 4) - +e.date.slice(0, 4)) * 12 + (+day.slice(5, 7) - +e.date.slice(5, 7));
      return [k, k - 1].some(function (n) { if (n < 0) return false; var d = T.days(T.addMonths(e.date, n), day); return d >= 0 && d <= Math.min(27, span); });
    }
    return from <= span;
  }
  function months(s) {
    var m = /^(\d{4})-(\d\d)$/.exec(s.start), start = m && +m[2] >= 1 && +m[2] <= 12 ? s.start + '-01' : '2027-01-01', out = [];
    for (var i = 0; i < Math.max(1, Math.min(24, num(s.total) || 12)); i++) out.push(T.addMonths(start, i));
    return out;
  }
  function events(s, day) { return s.events.filter(function (e) { return hits(e, day); }); }
  function month(s, first, per) {
    var y = +first.slice(0, 4), hol = s.hol ? holidays(y) : {}, off = (T.dow(first) - (s.week === 'mon' ? 1 : 0) + 7) % 7, n = T.days(first, T.addMonths(first, 1)), big = per <= 3, cells = '', i;
    var H = { 1: 104, 2: 64, 3: 84, 6: 32, 12: 24 }[per], F = { 1: 16, 2: 13, 3: 12, 6: 12, 12: 10.5 }[per], max = { 1: 4, 2: 2, 3: 3 }[per];
    var days = s.week === 'mon' ? [1, 2, 3, 4, 5, 6, 0] : [0, 1, 2, 3, 4, 5, 6];
    for (i = 0; i < off; i++) cells += '<div style="background:#f6f9f8;' + (big ? 'border:1px solid #dbe5e2;' : '') + 'height:' + H + 'px"></div>';
    for (i = 0; i < n; i++) {
      var d = T.addDays(first, i), ev = events(s, d), h = hol[d], w = T.dow(d) % 6 === 0;
      if (big) {
        var lines = (h ? ['<div style="color:#8a3f1f;font-style:italic">' + h + '</div>'] : []).concat(ev.map(function (e) { return '<div style="background:' + esc(e.color) + ';color:#fff;border-radius:3px;padding:0 3px;margin-top:1px;overflow:hidden;' + (per === 3 ? 'max-height:20px;overflow-wrap:anywhere' : 'white-space:nowrap;text-overflow:ellipsis') + '">' + esc(e.text) + '</div>'; }));
        if (lines.length > max) lines = lines.slice(0, max - 1).concat('<div>+' + (lines.length - max + 1) + ' more</div>');
        cells += '<div style="border:1px solid #c9d6d3;height:' + H + 'px;box-sizing:border-box;padding:2px 3px;overflow:hidden;font-size:' + (per === 1 ? 11 : 8.5) + 'px;line-height:1.2;' + (w ? 'background:#f6f9f8' : '') + '"><b style="font-size:' + F + 'px">' + (i + 1) + '</b>' + lines.join('') + '</div>';
      } else {
        var mark = ev.length ? 'background:' + esc(ev[0].color) + ';color:#fff;font-weight:700;' : h ? 'background:#f3dccb;font-weight:700;' : w ? 'color:#5c6f75;' : '';
        cells += '<div style="height:' + H + 'px;display:flex;align-items:center;justify-content:center;font-size:' + F + 'px"><span style="border-radius:4px;padding:2px 5px;' + mark + '">' + (i + 1) + '</span></div>';
      }
    }
    return '<div><div style="text-align:center;font-weight:700;color:#12454a;font-size:' + { 1: 28, 2: 19, 3: 17, 6: 16, 12: 13 }[per] + 'px;margin-bottom:4px">' + T.MON[+first.slice(5, 7) - 1] + ' ' + y + '</div><div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr))">' +
      days.map(function (x) { return '<div style="text-align:center;font-weight:700;color:#4c6068;font-size:' + (per === 1 ? 12 : per === 12 ? 8.5 : 9.5) + 'px;padding:2px 0">' + T.DAY[x].slice(0, per === 1 ? 9 : big ? 3 : 2) + '</div>'; }).join('') + cells + '</div></div>';
  }
  /* Dates listed under the small layouts, where a day box has no room for words. */
  function list(s, ms) {
    var out = [], end = T.addMonths(ms[ms.length - 1], 1), d, hol = {};
    ms.forEach(function (m) { if (s.hol) Object.assign(hol, holidays(+m.slice(0, 4))); });
    s.events.forEach(function (e) {
      if (T.ms(e.date) == null || !e.text.trim()) return;
      var rep = { week: 'every ' + T.DAY[T.dow(e.date)], two: 'every 2 weeks from ' + T.date(e.date, 'short'), month: 'monthly on day ' + +e.date.slice(8) }[e.repeat], show = null;
      for (d = ms[0]; d < end; d = T.addDays(d, 1)) if (hits(e, d)) { show = d; break; }
      if (show) out.push([show, '<span style="color:' + esc(e.color) + '">&#9632;</span> <b>' + (rep || T.date(e.date, 'short') + (e.end > e.date ? '–' + T.date(e.end, 'short') : '')) + '</b> ' + esc(e.text)]);
    });
    Object.keys(hol).forEach(function (k) { if (k >= ms[0] && k < end) out.push([k, '<b>' + T.date(k, 'short') + '</b> ' + hol[k]]); });
    return out.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; }).map(function (x) { return x[1]; });
  }
  function make(id, title, lead, per, total) {
    T.tools[id] = {
      title: title, lead: lead, printLabel: 'Print my calendar', holidays: holidays, hits: hits, months: months,
      defaults: function () { return { title: '', start: '2027-01', total: total, per: per, week: 'sun', hol: true, events: [event(), event(), event()] }; },
      shape: function () { var d = this.defaults(); d.events = [event()]; return d; },
      blank: event,
      repair: function (s) { if (!s.events.length) s.events.push(event()); if (['1', '2', '3', '6', '12'].indexOf(s.per) < 0) s.per = per; if (['1', '2', '3', '6', '12', '24'].indexOf(s.total) < 0) s.total = total; s.events.forEach(function (e) { if (!/^#[0-9a-f]{6}$/i.test(e.color)) e.color = COLORS[0][0]; }); },
      example: function () {
        var s = this.defaults(); s.title = 'Willow Lane team calendar';
        s.events = [['2027-01-15', '', 'Quarterly tax payment', 4, 'no'], ['2027-01-06', '', 'Team meeting', 1, 'two'], ['2027-02-08', '2027-02-12', 'Spring stock arrives', 0, 'no'], ['2027-03-19', '2027-03-21', 'Craft fair', 2, 'no']].map(function (e) { return { date: e[0], end: e[1], text: e[2], color: COLORS[e[3]][0], repeat: e[4] }; });
        return s;
      },
      view: function (s) {
        return '<h3>1. Choose the calendar</h3><div class="tt-grid">' + T.f(s, 'First month (YYYY-MM)', 'start', 'month', { pattern: '\\d{4}-\\d{2}' }) + T.sel(s, 'How many months', 'total', [['1', '1 month'], ['2', '2 months'], ['3', '3 months'], ['6', '6 months'], ['12', '12 months'], ['24', '24 months']]) + T.sel(s, 'Months on each page', 'per', [['1', '1 (large boxes)'], ['2', '2'], ['3', '3 side by side'], ['6', '6'], ['12', '12 (full year)']]) + T.sel(s, 'Week starts on', 'week', [['sun', 'Sunday'], ['mon', 'Monday']]) + T.f(s, 'Title (optional)', 'title', 'text', { maxlength: 60 }) + '</div>' + T.f(s, 'Show US federal holidays', 'hol', 'check') +
          '<h3>2. Add your dates</h3>' + T.rows(s, 'events', '1.8fr 1.1fr 1.1fr 1.1fr .9fr', [['What', 'text', 'text', { wide: 1, maxlength: 60 }], ['Date', 'date', 'date'], ['Last day (if longer)', 'end', 'date'], ['Repeat', 'repeat', [['no', 'No'], ['week', 'Weekly'], ['two', 'Every 2 weeks'], ['month', 'Monthly']]], ['Color', 'color', COLORS]], 'Add date') + '<div data-out="sum"></div>';
      },
      outs: function (s) {
        var ms = months(s), bad = [], end = T.addMonths(ms[ms.length - 1], 1);
        s.events.forEach(function (e) {
          if (e.text && !e.date) bad.push(e.text + ': add a date.');
          else if (e.text && (e.date >= end || (e.repeat === 'no' && (e.end > e.date ? e.end : e.date) < ms[0]))) bad.push(e.text + ' is outside the months you chose, so it will not print.');
          if (e.end && e.end < e.date) bad.push((e.text || 'A date') + ': the last day is before the first day.');
        });
        return { sum: '<p class="tt-note">' + T.date(ms[0], 'long').replace(' 1,', '') + ' to ' + T.date(ms[ms.length - 1], 'long').replace(' 1,', '') + ', ' + Math.ceil(ms.length / (+s.per)) + (ms.length > +s.per ? ' pages' : ' page') + '.</p>' + T.warn(bad) };
      },
      sheet: function (s) {
        var ms = months(s), n = +s.per, land = n !== 2 && n !== 6, W = land ? 11 : 8.5, H = land ? 8.5 : 11, cols = { 1: 1, 2: 1, 3: 3, 6: 2, 12: 4 }[n], html = '';
        for (var i = 0; i < ms.length; i += n) {
          var part = ms.slice(i, i + n), notes = n >= 6 || n === 3 ? list(s, part) : [], cap = { 3: 24, 6: 24, 12: 28 }[n], extra = notes.length - cap;
          if (extra > 0) notes = notes.slice(0, cap - 1).concat('and ' + (extra + 1) + ' more');
          html += '<div class="tt-page" style="width:' + W + 'in;height:' + (H - .01) + 'in;padding:.4in .45in">' + (s.title ? '<div style="font-size:20px;font-weight:800;text-align:center;margin-bottom:8px">' + esc(s.title) + '</div>' : '') +
            '<div style="display:grid;gap:' + (n === 12 ? 9 : 16) + 'px ' + (n === 3 ? 14 : 24) + 'px;grid-template-columns:repeat(' + cols + ',minmax(0,1fr))">' + part.map(function (m) { return month(s, m, n); }).join('') + '</div>' +
            (notes.length ? '<div style="columns:' + (land ? 4 : 3) + ';column-gap:16px;font-size:9px;line-height:1.35;margin-top:9px">' + notes.map(function (x) { return '<div style="break-inside:avoid">' + x + '</div>'; }).join('') + '</div>' : '') +
            '<div style="position:absolute;right:.45in;bottom:.16in;font-size:8px;color:#5c6f75">nexalyplanner.com</div></div>';
        }
        return { page: 'size:' + W + 'in ' + H + 'in;margin:0', html: html };
      }
    };
  }
  make('yearly-calendar-2027', 'Make your own 2027 calendar', 'Add birthdays, deadlines and days off, choose how many months to show and print a calendar with your own dates already on it.', '12', '12');
  make('three-month-calendar-2027', 'Make your own 2, 3 or 6 month calendar', 'Choose the first month, add your deadlines and events, and print a calendar with them already filled in.', '3', '3');
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

/* Project timeline: start and finish dates from task lengths and dependencies, with a bar chart. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  function letters(i) { return i < 26 ? String.fromCharCode(65 + i) : 'T' + (i + 1); }
  function task(id) { return { id: id || '', name: '', days: '1', after: '', from: '', owner: '' }; }
  function key(v) { return v.trim().toUpperCase(); }
  function preds(t) { return t.after.split(/[,;\s]+/).map(key).filter(Boolean); }
  function off(s, iso) { return s.week === '5' && T.dow(iso) % 6 === 0; }
  function on(s, iso) { while (off(s, iso)) iso = T.addDays(iso, 1); return iso; } // that day or the next workday
  /* Work in whole workday numbers from the project start, then turn numbers back into dates. */
  function plan(s) {
    var errors = [], start = T.ms(s.start) == null ? null : on(s, s.start), dates = [];
    var list = s.tasks.filter(function (t) { return t.name.trim() || t.after.trim(); }), by = {}, done = {}, busy = {};
    function dateOf(n) { var d; if (!dates.length) dates.push(start); while (dates.length <= n) { d = on(s, T.addDays(dates[dates.length - 1], 1)); dates.push(d); } return dates[n]; }
    function indexOf(iso) { var n = 0; iso = on(s, iso); while (dateOf(n) < iso && n < 4000) n++; return n; }
    if (!start) return { rows: [], errors: list.length ? ['Add the project start date.'] : [] };
    list.forEach(function (t) { var k = key(t.id); if (!k) errors.push((t.name || 'A task') + ' needs an ID.'); else if (by[k]) errors.push('ID ' + k + ' is used twice.'); else by[k] = t; if (!(num(t.days) >= 1)) errors.push((t.name || k) + ': enter 1 or more workdays.'); });
    list.forEach(function (t) { preds(t).forEach(function (p) { if (!by[p]) errors.push((t.name || t.id) + ' waits for ' + p + ', but no task has that ID.'); }); });
    if (errors.length) return { rows: [], errors: errors };
    function early(k) {
      if (done[k]) return done[k];
      if (busy[k]) { errors.push('Tasks wait for each other in a circle at ' + k + '. Remove one of the links.'); return { s: 0, f: 0 }; }
      busy[k] = 1; var t = by[k], n = T.ms(t.from) != null && t.from > start ? indexOf(t.from) : 0;
      preds(t).forEach(function (p) { n = Math.max(n, early(p).f + 1); });
      busy[k] = 0; return (done[k] = { t: t, k: k, s: n, f: n + Math.min(1500, Math.floor(num(t.days))) - 1 });
    }
    var rows = list.map(function (t) { return early(key(t.id)); }); if (errors.length) return { rows: [], errors: errors.slice(0, 1) };
    var end = rows.reduce(function (m, r) { return Math.max(m, r.f); }, 0);
    // Slack: how many workdays a task can slip before the project finish moves.
    function late(r) { if (r.late != null) return r.late; r.late = rows.reduce(function (m, q) { return preds(q.t).indexOf(r.k) > -1 ? Math.min(m, late(q) - (q.f - q.s) - 1) : m; }, end); return r.late; }
    rows.forEach(function (r) { r.slack = late(r) - r.f; r.start = dateOf(r.s); r.finish = dateOf(r.f); });
    return { rows: rows, errors: [], start: rows.length ? dateOf(0) : start, finish: rows.length ? dateOf(end) : '', days: rows.length ? end + 1 : 0 };
  }
  function chart(p) {
    if (!p.rows.length) return '';
    var span = T.days(p.start, p.finish) + 1, step = Math.max(1, Math.ceil(span / 7)), ticks = '';
    for (var i = 0; i < span; i += step) ticks += '<span style="position:absolute;left:' + i / span * 100 + '%;font-size:10px;white-space:nowrap;border-left:1px solid #9fb3ad;padding-left:2px">' + T.date(T.addDays(p.start, i), 'short') + '</span>';
    return '<div role="img" aria-label="Bar chart of the task dates listed in the table"><div style="display:grid;grid-template-columns:minmax(90px,26%) 1fr;gap:3px 8px;font-size:12px;min-width:480px"><span></span><div style="position:relative;height:16px">' + ticks + '</div>' + p.rows.map(function (r) {
      var l = T.days(p.start, r.start) / span * 100, w = (T.days(r.start, r.finish) + 1) / span * 100;
      return '<span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:20px">' + esc(r.t.name || r.k) + '</span><div style="position:relative;height:20px;background:#f0f5f4"><i style="position:absolute;top:3px;bottom:3px;left:' + l + '%;width:' + w + '%;border-radius:3px;background:' + (r.slack ? '#5a9aa8' : '#b4532f') + '"></i></div>';
    }).join('') + '</div></div><p class="tt-hint"><span style="color:#b4532f">&#9632;</span> No spare time: a delay here moves the finish date. <span style="color:#5a9aa8">&#9632;</span> Has spare days.</p>';
  }
  function table(p) { return T.table(['ID', 'Task', 'Owner', 'Start', 'Finish', 'Spare workdays'], p.rows.map(function (r) { return [esc(r.t.id), esc(r.t.name), esc(r.t.owner), T.date(r.start), T.date(r.finish), r.slack || 'None']; })); }
  T.tools['project-timeline-template'] = {
    title: 'Build your project timeline', lead: 'Enter each task, how many workdays it takes and what it waits for. The start and finish dates are worked out for you, and moving one task moves everything after it.',
    printLabel: 'Print the timeline', plan: plan,
    defaults: function () { return { name: '', start: '', week: '5', tasks: ['A', 'B', 'C'].map(task) }; },
    init: function (s) { s.start = T.today(); },
    shape: function () { var d = this.defaults(); d.tasks = [task()]; return d; },
    blank: function (_, s) { var used = s.tasks.map(function (t) { return key(t.id); }), i = 0; while (used.indexOf(letters(i)) > -1) i++; return task(letters(i)); },
    repair: function (s) { if (!s.tasks.length) s.tasks.push(task('A')); if (s.week !== '7') s.week = '5'; },
    example: function () { return { name: 'Product brochure', start: '2026-12-07', week: '5', tasks: [['A', 'Confirm scope', '2', '', 'Lead'], ['B', 'Draft layout', '3', 'A', 'Designer'], ['C', 'Collect content', '2', 'A', 'Editor'], ['D', 'Review draft', '1', 'B, C', 'Lead']].map(function (t) { return { id: t[0], name: t[1], days: t[2], after: t[3], from: '', owner: t[4] }; }) }; },
    view: function (s) {
      return '<div class="tt-grid">' + T.f(s, 'Project', 'name', 'text', { maxlength: 80 }) + T.f(s, 'Project start', 'start', 'date') + T.sel(s, 'Workdays', 'week', [['5', 'Monday to Friday'], ['7', 'Every day']]) + '</div><p class="tt-hint">In “Waits for”, enter the IDs of the tasks that must finish first, such as A or B, C. Public holidays are not skipped, so add a day where you need one.</p>' +
        T.rows(s, 'tasks', '.5fr 2fr .7fr .9fr 1.2fr 1fr', [['ID', 'id', 'text', { maxlength: 6 }], ['Task', 'name', 'text', { wide: 1, maxlength: 80 }], ['Workdays', 'days', 'number', { min: 1, step: 1 }], ['Waits for', 'after', 'text', { maxlength: 60 }], ['Not before', 'from', 'date'], ['Owner', 'owner', 'text', { maxlength: 40 }]], 'Add task') + '<h3>Your timeline</h3><div data-out="plan"></div>';
    },
    outs: function (s) {
      var p = plan(s); if (p.errors.length) return { plan: T.warn(p.errors) }; if (!p.rows.length) return { plan: '<p class="tt-hint">Name your first task to see its dates.</p>' };
      return { plan: T.stats([['project finish', T.date(p.finish)], ['workdays in total', p.days], ['tasks with no spare time', p.rows.filter(function (r) { return !r.slack; }).length]]) + '<div class="tt-scroll">' + chart(p) + '</div><div class="tt-scroll">' + table(p) + '</div>' };
    },
    check: function (s) { var p = plan(s); return p.errors[0] || (p.rows.length ? '' : 'Add at least one task first.'); },
    csv: function (s) { return [['ID', 'Task', 'Waits for', 'Workdays', 'Start', 'Finish', 'Spare workdays', 'Owner']].concat(plan(s).rows.map(function (r) { return [r.t.id, r.t.name, r.t.after, r.t.days, r.start, r.finish, r.slack, r.t.owner]; })); },
    sheet: function (s) { var p = plan(s); return { page: 'size:landscape;margin:11mm', html: T.doc('<h3>Project timeline' + (s.name ? ': ' + esc(s.name) : '') + '</h3><p>' + (p.rows.length ? 'Start: <b>' + T.date(p.start) + '</b> &middot; Finish: <b>' + T.date(p.finish) + '</b> &middot; ' + p.days + ' workdays' : 'Your tasks will appear here.') + '</p>' + chart(p) + (p.rows.length ? table(p) : '')) }; }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

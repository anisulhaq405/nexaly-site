/* Teacher planner: weekly lesson plans, gradebook and seating chart. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num, D = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
  function lessonRow(n) { return { n: n || '', c: ['', '', '', '', ''] }; }
  function week(names) { return { rows: (names || ['Objective', 'Activity', 'Materials', 'Homework']).map(lessonRow), notes: '' }; }
  function student(s, name) { return { name: name || '', scores: s.work.map(function () { return ''; }) }; }
  function current(s) { return s.weeks[s.week]; }
  function openWeek(s, iso) {
    if (T.ms(iso) == null) iso = s.week; iso = T.monday(iso);
    if (!s.weeks[iso]) { var now = current(s); s.weeks[iso] = week(now && now.rows.map(function (r) { return r.n; })); }
    s.week = iso;
  }
  function letter(s, pct) {
    var g = [['A', s.gA], ['B', s.gB], ['C', s.gC], ['D', s.gD]].filter(function (x) { return num(x[1]) != null && pct + 1e-9 >= num(x[1]); })[0];
    return g ? g[0] : 'F';
  }
  function grade(s, st) { // blank or "ex" scores are left out of the total
    var got = 0, max = 0;
    s.work.forEach(function (w, i) { var a = num(st.scores[i]), m = num(w.max); if (a != null && m > 0) { got += a; max += m; } });
    if (!max) return null;
    var pct = got / max * 100; return { got: T.cents(got), max: T.cents(max), pct: pct, letter: letter(s, pct) };
  }
  function names(s) { return s.students.map(function (x) { return x.name.trim(); }).filter(Boolean); }
  function average(s) { var g = s.students.map(function (x) { return grade(s, x); }).filter(Boolean); return g.length ? g.reduce(function (t, x) { return t + x.pct; }, 0) / g.length : null; }
  function dims(s) { return { r: Math.max(1, Math.min(10, Math.floor(num(s.seatRows) || 5))), c: Math.max(1, Math.min(10, Math.floor(num(s.seatCols) || 6))) }; }
  function sizeSeats(s) { var d = dims(s), n = d.r * d.c, extra = s.seats.slice(n).filter(Boolean); s.seats = s.seats.slice(0, n); while (s.seats.length < n) s.seats.push(''); extra.forEach(function (x) { var i = s.seats.indexOf(''); if (i > -1) s.seats[i] = x; }); }
  function fill(s, list) { var d = dims(s); s.seats = []; for (var i = 0; i < d.r * d.c; i++) s.seats.push(list[i] || ''); s.pick = ''; }
  var DEFAULT_WEEK = '2027-01-04';
  T.tools['teacher-planner-printable'] = {
    title: 'Plan your week, grades and seating',
    lead: 'Fill in lesson plans week by week, enter scores to get percentages and letter grades, and arrange a seating chart from your class list. Print each one when it is ready.',
    printLabel: 'Print this page',
    privacy: 'What you type stays in this browser and is not sent to us. Student names and grades are education records, so use Save only on a computer that is yours or your school’s, and follow your district’s rules. You can use initials instead of names.',
    grade: grade, openWeek: openWeek, sizeSeats: sizeSeats,
    defaults: function () {
      var s = { tab: 'lesson', teacher: '', cls: '', week: DEFAULT_WEEK, jump: '', weeks: {}, work: [{ name: 'Quiz 1', max: '10' }, { name: 'Homework 1', max: '20' }, { name: 'Test 1', max: '50' }], students: [], gA: '90', gB: '80', gC: '70', gD: '60', seatRows: '5', seatCols: '6', seats: [], pick: '' };
      s.weeks[DEFAULT_WEEK] = week(); s.students = [student(s), student(s), student(s)]; sizeSeats(s); return s;
    },
    init: function (s) { var w = s.weeks[DEFAULT_WEEK]; s.weeks = {}; s.week = T.monday(T.today()); s.weeks[s.week] = w; },
    shape: function () { var d = this.defaults(); return Object.assign(d, { weeks: { '*': { rows: [{ n: '', c: [''] }], notes: '' } }, work: [{ name: '', max: '' }], students: [{ name: '', scores: [''] }], seats: [''] }); },
    repair: function (s) {
      if (['lesson', 'grades', 'seats'].indexOf(s.tab) < 0) s.tab = 'lesson';
      if (T.ms(s.week) == null) s.week = T.monday(T.today());
      Object.keys(s.weeks).forEach(function (k) { if (T.ms(k) == null) delete s.weeks[k]; else s.weeks[k].rows.forEach(function (r) { while (r.c.length < 5) r.c.push(''); r.c.length = 5; }); });
      openWeek(s, s.week); if (!current(s).rows.length) current(s).rows.push(lessonRow());
      if (!s.work.length) s.work.push({ name: '', max: '' }); if (!s.students.length) s.students.push(student(s));
      s.students.forEach(function (x) { x.scores.length = Math.min(x.scores.length, s.work.length); while (x.scores.length < s.work.length) x.scores.push(''); });
      sizeSeats(s); s.pick = '';
    },
    example: function () {
      var s = this.defaults(); s.teacher = 'Ms. Rivera'; s.cls = 'Grade 4 math'; s.weeks = {}; s.week = '2027-01-11';
      s.weeks[s.week] = { notes: 'Wednesday: classroom observation. Enter quiz scores on Friday.', rows: [
        { n: 'Objective', c: ['Compare fractions with fraction strips', 'Use 1/2 as a benchmark', 'Order three fractions', 'Find equivalent fractions', 'Check understanding'] },
        { n: 'Activity', c: ['Fraction strips in pairs', 'Floor number line', 'Card sort in pairs', 'Area models on grid paper', '10-question quiz and review'] },
        { n: 'Materials', c: ['Fraction strips', 'Tape, number cards', 'Card sets', 'Grid paper', 'Quiz copies'] },
        { n: 'Homework', c: ['p. 112 #1–8', 'p. 114 #1–6', 'None', 'p. 118 #2–10', 'None'] }] };
      s.students = [['Student A', '9', '18', '44'], ['Student B', '7', '15', '39'], ['Student C', '10', '20', ''], ['Student D', '6', '', '31'], ['Student E', '8', '17', '47'], ['Student F', '9', '16', '41']].map(function (x) { return { name: x[0], scores: x.slice(1) }; });
      s.seatRows = '2'; s.seatCols = '4'; fill(s, names(s)); return s;
    },
    blank: function (list, s) { return list === 'work' ? { name: '', max: '' } : list === 'students' ? student(s) : lessonRow(); },
    view: function (s) {
      var tabs = '<div class="tt-bar" role="group" aria-label="Choose a page">' + [['lesson', 'Lesson plan'], ['grades', 'Gradebook'], ['seats', 'Seating chart']].map(function (t) { return T.btn(t[1], 'tab:' + t[0], { 'aria-pressed': s.tab === t[0] }); }).join('') + '</div><div class="tt-grid">' + T.f(s, 'Teacher', 'teacher') + T.f(s, 'Class', 'cls') + '</div>', w = current(s), p = 'weeks.' + s.week;
      if (s.tab === 'grades') return tabs + '<h3>Assignments</h3><p class="tt-hint">Add each assignment and its points, then type scores below. Leave a score empty if it is excused or not graded yet, so it does not lower the grade.</p>' + T.rows(s, 'work', '2fr 1fr', [['Assignment', 'name', 'text', { maxlength: 40, 'data-r': 1 }], ['Points possible', 'max', 'number', { min: 0, 'data-r': 1 }]], 'Add assignment') +
        '<h3>Scores</h3><div class="tt-scroll"><table><thead><tr><th scope="col">Student</th>' + s.work.map(function (x) { return '<th scope="col">' + (esc(x.name) || 'Assignment') + '<br>/ ' + (esc(x.max) || '?') + '</th>'; }).join('') + '<th></th></tr></thead><tbody>' +
        s.students.map(function (st, i) { return '<tr><td><input aria-label="Student ' + (i + 1) + ' name" data-m="students.' + i + '.name" value="' + esc(st.name) + '" style="min-width:140px"></td>' + st.scores.map(function (v, j) { return '<td><input inputmode="decimal" aria-label="' + esc((st.name || 'Student ' + (i + 1)) + ', ' + (s.work[j].name || 'assignment ' + (j + 1))) + '" data-m="students.' + i + '.scores.' + j + '" value="' + esc(v) + '" style="min-width:64px"></td>'; }).join('') + '<td>' + T.btn('Remove', 'del:students:' + i, { 'aria-label': 'Remove student ' + (i + 1) }) + '</td></tr>'; }).join('') + '</tbody></table></div><div class="tt-bar">' + T.btn('Add student', 'add:students') + '</div>' +
        '<details><summary>Paste a class list</summary><label>One name per line<textarea id="tt-paste" rows="5"></textarea></label><div class="tt-bar">' + T.btn('Add these students', 'paste') + '</div></details>' +
        '<details><summary>Change the grade scale</summary><div class="tt-grid">' + [['A', 'gA'], ['B', 'gB'], ['C', 'gC'], ['D', 'gD']].map(function (g) { return T.f(s, g[0] + ' from (%)', g[1], 'number', { min: 0, max: 100 }); }).join('') + '</div></details><h3>Results</h3><div data-out="grades"></div>';
      if (s.tab === 'seats') {
        var d = dims(s);
        return tabs + '<p class="tt-hint">The class list comes from the Gradebook tab. Press one seat and then another to swap them.</p><div class="tt-grid">' + T.f(s, 'Rows of desks', 'seatRows', 'number', { min: 1, max: 10, step: 1, 'data-r': 1 }) + T.f(s, 'Desks in each row', 'seatCols', 'number', { min: 1, max: 10, step: 1, 'data-r': 1 }) + '</div><div class="tt-bar">' + T.btn('Fill from class list', 'fill') + T.btn('Shuffle seats', 'shuffle') + '</div><div data-out="room"></div>' +
          '<p class="tt-hint" style="text-align:center">Front of the room</p><div class="tt-scroll"><div style="display:grid;gap:8px;grid-template-columns:repeat(' + d.c + ',minmax(84px,1fr))">' + s.seats.map(function (n, i) { return T.btn(n || 'Empty', 'seat:' + i, { 'aria-pressed': s.pick === String(i), 'aria-label': 'Row ' + (Math.floor(i / d.c) + 1) + ', desk ' + (i % d.c + 1) + ': ' + (n || 'empty') }); }).join('') + '</div></div>';
      }
      return tabs + '<div class="tt-bar">' + T.btn('← Previous week', 'week:-7') + T.btn('Next week →', 'week:7') + T.btn('Copy this week to next week', 'copy') + '</div><div class="tt-grid">' + T.f(s, 'Go to the week of', 'jump', 'date', { 'data-r': 1 }) + '</div><h3>Week of ' + T.date(s.week, 'long') + '</h3><p class="tt-hint">Rename a row to use it for subjects or periods instead, such as Reading or Period 2.</p>' +
        w.rows.map(function (r, i) {
          return '<details open><summary>' + (esc(r.n) || 'Row ' + (i + 1)) + '</summary><div class="tt-grid">' + T.f(s, 'Row name', p + '.rows.' + i + '.n', 'text', { maxlength: 40 }) + '</div><div class="tt-grid" style="grid-template-columns:repeat(auto-fit,minmax(145px,1fr))">' + D.map(function (day, j) { return T.f(s, day, p + '.rows.' + i + '.c.' + j, 'area'); }).join('') + '</div>' + T.btn('Remove this row', 'del:' + p + '.rows:' + i) + '</details>';
        }).join('') + '<div class="tt-bar">' + T.btn('Add a row', 'add:' + p + '.rows') + '</div>' + T.f(s, 'Notes for the week', p + '.notes', 'area');
    },
    changed: function (s, m) {
      if (m === 'jump') { openWeek(s, s.jump); s.jump = ''; }
      else if (m === 'seatRows' || m === 'seatCols') sizeSeats(s);
    },
    added: function (s, list) { if (list === 'work') s.students.forEach(function (x) { while (x.scores.length < s.work.length) x.scores.push(''); }); },
    removed: function (s, list, i) { if (list === 'work') s.students.forEach(function (x) { x.scores.splice(i, 1); while (x.scores.length < s.work.length) x.scores.push(''); }); },
    outs: function (s) {
      if (s.tab === 'grades') {
        var rows = s.students.filter(function (x) { return x.name || grade(s, x); }), avg = average(s), over = [];
        s.students.forEach(function (x) { s.work.forEach(function (w, i) { if (num(x.scores[i]) != null && num(w.max) != null && num(x.scores[i]) > num(w.max)) over.push((x.name || 'A student') + ' has more than ' + w.max + ' points on ' + (w.name || 'an assignment') + '. Check it unless it is extra credit.'); }); });
        return { grades: T.stats([['students', rows.length], ['class average', avg == null ? '—' : avg.toFixed(1) + '%']]) + (rows.length ? '<div class="tt-scroll">' + T.table(['Student', 'Points', 'Percent', 'Grade'], rows.map(function (x) { var g = grade(s, x); return [esc(x.name) || 'No name', g ? g.got + ' / ' + g.max : '&mdash;', g ? g.pct.toFixed(1) + '%' : '&mdash;', g ? g.letter : '&mdash;']; })) + '</div>' : '') + T.warn(over) };
      }
      if (s.tab === 'seats') { var n = names(s), seated = s.seats.filter(Boolean).length; return { room: n.length > s.seats.length ? '<div class="tt-warn">' + n.length + ' students but only ' + s.seats.length + ' desks. Add rows or desks.</div>' : '<p class="tt-hint">' + seated + ' of ' + n.length + ' students seated.</p>' }; }
      return {};
    },
    actions: {
      tab: function (s, t) { s.tab = t; },
      week: function (s, n) { openWeek(s, T.addDays(s.week, +n)); },
      copy: function (s, _, api) {
        var next = T.addDays(s.week, 7), w = s.weeks[next];
        if (w && (w.notes || w.rows.some(function (r) { return r.c.some(Boolean); })) && !confirm('Next week already has a plan. Replace it?')) return false;
        s.weeks[next] = T.copy(current(s)); s.week = next; api.say('Copied. You are now on the week of ' + T.date(next) + '.');
      },
      paste: function (s, _, api) {
        var list = api.root.querySelector('#tt-paste').value.split(/\r?\n/).map(function (x) { return x.trim().slice(0, 80); }).filter(Boolean).slice(0, 200);
        if (!list.length) { api.say('Type or paste some names first.'); return false; }
        s.students = s.students.filter(function (x) { return x.name || x.scores.some(Boolean); }).concat(list.map(function (n) { return student(s, n); })); api.say(list.length + ' students added.');
      },
      fill: function (s, _, api) { if (!names(s).length) { api.say('Add names on the Gradebook tab first.'); return false; } fill(s, names(s)); },
      shuffle: function (s, _, api) {
        var l = names(s); if (!l.length) { api.say('Add names on the Gradebook tab first.'); return false; }
        for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } fill(s, l);
      },
      seat: function (s, i) { if (s.pick === '') { s.pick = i; return; } var a = +s.pick, t = s.seats[a]; s.seats[a] = s.seats[+i]; s.seats[+i] = t; s.pick = ''; }
    },
    sheet: function (s) {
      var who = [s.teacher, s.cls].filter(Boolean).map(esc).join(' &middot; ');
      if (s.tab === 'grades') return { page: 'size:landscape;margin:10mm', html: T.doc('<h3>Gradebook</h3><p>' + who + '</p>' + T.table(['Student'].concat(s.work.map(function (w) { return esc(w.name) + '<br>/ ' + esc(w.max); }), ['Points', '%', 'Grade']), s.students.map(function (x) { var g = grade(s, x); return [esc(x.name) || '&nbsp;'].concat(x.scores.map(esc), g ? [g.got + ' / ' + g.max, g.pct.toFixed(1), g.letter] : ['', '', '']); }))) };
      if (s.tab === 'seats') { var d = dims(s); return { page: 'size:landscape;margin:10mm', html: T.doc('<h3>Seating chart</h3><p>' + who + '</p><div style="text-align:center;border:2px solid #12454a;padding:6px;margin:14px 0;font-weight:700">BOARD / FRONT OF ROOM</div><div style="display:grid;gap:12px;grid-template-columns:repeat(' + d.c + ',1fr)">' + s.seats.map(function (n) { return '<div class="keep" style="border:1px solid #7f9691;border-radius:6px;min-height:58px;padding:6px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:600;overflow-wrap:anywhere">' + esc(n) + '</div>'; }).join('') + '</div>') }; }
      var w = current(s);
      return { page: 'size:landscape;margin:10mm', html: T.doc('<h3>Weekly lesson plan</h3><p>' + (who ? who + ' &middot; ' : '') + 'Week of ' + T.date(s.week, 'long') + '</p>' + T.table([''].concat(D.map(function (day, i) { return day + '<br><span style="font-weight:400">' + T.date(T.addDays(s.week, i), 'short') + '</span>'; })), w.rows.map(function (r) { return ['<b style="display:block;min-width:82px">' + esc(r.n) + '</b>'].concat(r.c.map(function (c) { return '<div style="min-height:62px;white-space:pre-line">' + esc(c) + '</div>'; })); })) + '<p><b>Notes:</b> ' + (esc(w.notes) || '<br>&nbsp;') + '</p>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

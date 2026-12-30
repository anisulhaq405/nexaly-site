/* Dopamine menu maker with a picker and a break timer. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var SECTIONS = [
    ['appetizers', 'Appetizers', 'Quick boosts, 2–10 minutes', '5', ['Walk around the block', 'Play one favorite song loud', 'Make tea and drink it by a window', 'Stretch for 5 minutes', 'Text a friend something funny', 'Water the plants', 'Pet your dog or cat']],
    ['mains', 'Mains', 'Longer and more rewarding, 30+ minutes', '45', ['Bike ride, run or gym class', 'Cook a new recipe', 'An hour of a hobby', 'Call a family member', 'Gardening', 'Visit a library or bookshop']],
    ['sides', 'Sides', 'Pair with a boring task', '', ['Podcast while folding laundry', 'Playlist while doing invoices', 'Body-doubling video call for admin', 'Nice pen and coffee for paperwork']],
    ['desserts', 'Desserts', 'Easy to overdo, so use a timer', '10', ['Social media scroll', 'One episode of a show', 'A phone game', 'Online window-shopping (no cart)']],
    ['specials', 'Specials', 'Bigger treats to plan for', '', ['Concert or live game', 'Day trip somewhere new', 'Weekend project or class']]
  ];
  var timer = null;
  function blank() { return { t: '', min: '' }; }
  function options(s, section, minutes) {
    return s[section].filter(function (x) { return x.t.trim() && (minutes == null || section === 'sides' || section === 'specials' || num(x.min) == null || num(x.min) <= minutes); });
  }
  function clock(sec) { return Math.floor(sec / 60) + ':' + (sec % 60 < 10 ? '0' : '') + sec % 60; }
  function stop() { if (timer) clearInterval(timer); timer = null; }
  function beep() {
    try { var A = window.AudioContext || window.webkitAudioContext, a = new A(), o = a.createOscillator(), g = a.createGain(); o.connect(g); g.connect(a.destination); g.gain.value = .08; o.frequency.value = 660; o.start(); o.stop(a.currentTime + .6); o.onended = function () { a.close(); }; } catch (e) {}
  }
  T.tools['dopamine-menu-template'] = {
    title: 'Build your dopamine menu',
    lead: 'Write your own menu, then let it pick a break that fits the time you have and start a timer so you get back to your task.',
    printLabel: 'Print my menu', options: options,
    defaults: function () { return { name: '', task: '', have: '10', from: 'appetizers', appetizers: [blank(), blank(), blank()], mains: [blank(), blank()], sides: [blank(), blank()], desserts: [blank(), blank()], specials: [blank()] }; },
    shape: function () { var d = this.defaults(); SECTIONS.forEach(function (x) { d[x[0]] = [blank()]; }); return d; },
    repair: function (s) { SECTIONS.forEach(function (x) { if (!s[x[0]].length) s[x[0]].push(blank()); }); if (!SECTIONS.some(function (x) { return x[0] === s.from; })) s.from = 'appetizers'; },
    blank: blank,
    example: function () {
      var s = this.defaults(); s.name = 'Sam'; s.task = 'Send 3 overdue invoices';
      SECTIONS.forEach(function (x) { s[x[0]] = x[4].slice(0, x[0] === 'appetizers' ? 5 : 3).map(function (t) { return { t: t, min: x[3] }; }); }); return s;
    },
    view: function (s) {
      return '<h3>1. Write your menu</h3><div class="tt-grid">' + T.f(s, 'Your name (optional)', 'name', 'text', { maxlength: 40 }) + '</div>' + SECTIONS.map(function (x) {
        var have = s[x[0]].map(function (i) { return i.t; }), ideas = x[4].map(function (t, i) { return [t, i]; }).filter(function (t) { return have.indexOf(t[0]) < 0; }).slice(0, 5);
        return '<h3>' + x[1] + '</h3><p class="tt-hint">' + x[2] + '</p>' + T.rows(s, x[0], '1fr 110px', [['Activity', 't', 'text', { wide: 1, maxlength: 70 }], ['Minutes', 'min', 'number', { min: 1, step: 1 }]], 'Add to ' + x[1].toLowerCase()) +
          (ideas.length ? '<div class="tt-bar" role="group" aria-label="Ideas for ' + x[1].toLowerCase() + '">' + ideas.map(function (t) { return T.btn('+ ' + t[0], 'idea:' + x[0] + ':' + t[1]); }).join('') + '</div>' : '');
      }).join('') + '<h3>2. Stuck right now? Pick a break</h3><div class="tt-grid">' + T.f(s, 'Minutes you have', 'have', 'number', { min: 1, step: 1 }) + T.sel(s, 'Choose from', 'from', SECTIONS.map(function (x) { return [x[0], x[1]]; })) + T.f(s, 'Task you will go back to', 'task', 'text', { maxlength: 80 }) + '</div><div class="tt-bar"><button type="button" class="tt-main" data-a="pick">Pick for me</button></div><div data-out="pick"></div>';
    },
    actions: {
      idea: function (s, arg) {
        arg = arg.split(':'); var x = SECTIONS.filter(function (q) { return q[0] === arg[0]; })[0], it = { t: x[4][+arg[1]], min: x[3] };
        var gap = s[x[0]].findIndex(function (r) { return !r.t.trim(); }); if (gap < 0) s[x[0]].push(it); else s[x[0]][gap] = it;
      },
      pick: function (s, _, api) {
        stop(); var o = options(s, s.from, num(s.have));
        if (!o.length) { api.out('pick', '<p class="tt-warn" role="status">Nothing on that part of your menu fits. Add an activity or allow more minutes.</p>'); return false; }
        var it = o[Math.floor(Math.random() * o.length)], m = num(it.min) || num(s.have) || 10;
        m = Math.max(1, Math.min(600, Math.round(m)));
        api.out('pick', '<div class="tt-note" role="status"><b style="font-size:20px">' + esc(it.t) + '</b><br>' + m + ' minutes' + (s.task ? ', then back to: ' + esc(s.task) : '') + '</div><div class="tt-bar">' + T.btn('Start a ' + m + '-minute timer', 'timer:' + m) + '</div>');
        return false;
      },
      timer: function (s, m, api) {
        stop(); var end = Date.now() + m * 60000;
        function tick() {
          var left = Math.max(0, Math.round((end - Date.now()) / 1000));
          if (!left) { stop(); beep(); api.out('pick', '<div class="tt-note" role="alert"><b style="font-size:20px">Time is up.</b><br>' + (s.task ? 'Back to: ' + esc(s.task) : 'Back to your task.') + '</div>'); return; }
          api.out('pick', '<div class="tt-stats"><div class="tt-stat"><b>' + clock(left) + '</b>left in your break</div></div><div class="tt-bar">' + T.btn('Stop the timer', 'stop') + '</div>');
        }
        tick(); timer = setInterval(tick, 1000); return false;
      },
      stop: function (s, _, api) { stop(); api.out('pick', ''); return false; }
    },
    sheet: function (s) {
      return { page: 'margin:0', html: '<div class="tt-page" style="width:8.5in;min-height:10.95in;background:#fbf7f0;padding:.4in"><div style="border:2px solid #c56a4a;outline:1px solid #c56a4a;outline-offset:4px;padding:.3in .5in;min-height:10.1in;box-sizing:border-box">' +
        '<div style="text-align:center;font:700 38px Georgia,serif;color:#3a2a2a">' + (s.name ? esc(s.name) + '’s ' : '') + 'Dopamine Menu</div><div style="text-align:center;font-size:13px;color:#4c6068">Pick from the menu when a task feels impossible to start. Set a timer, then go back.</div>' +
        SECTIONS.map(function (x) {
          var items = s[x[0]].filter(function (i) { return i.t.trim(); }); while (items.length < 2) items.push(blank());
          return '<div style="margin-top:16px;break-inside:avoid"><span style="font:700 21px Georgia,serif;color:#b4532f">' + x[1] + '</span> <span style="font-size:12px;color:#4c6068">' + x[2] + '</span>' + items.map(function (i) {
            return '<div style="display:flex;justify-content:space-between;gap:14px;border-bottom:1px solid #d9cfc4;padding:4px 2px;font-size:14px;min-height:20px"><span>' + esc(i.t) + '</span><span style="white-space:nowrap;color:#4c6068">' + (i.min ? esc(i.min) + ' min' : '') + '</span></div>';
          }).join('') + '</div>';
        }).join('') + '<div style="margin-top:22px;font-size:12px;line-height:1.6;break-inside:avoid"><b>House rules</b><br>1. Choose an appetizer before a dessert when you are stuck.<br>2. Start a timer and write the task you will return to: ' + (s.task ? '<b>' + esc(s.task) + '</b>' : '______________________') + '<br>3. Swap anything that stops working.</div></div></div>' };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

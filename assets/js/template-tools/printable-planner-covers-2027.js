/* Planner cover maker: the six original cover designs, redrawn as SVG so title, name, colors and size can change. */
(function (T) {
  'use strict';
  var esc = T.esc;
  var DESIGNS = { // background, pattern colors, text color
    terrazzo: ['Terrazzo', '#f6efe6', ['#d98b6a', '#2f6f6a', '#e7c27d', '#8fb3a8'], '#2b2b2b'],
    arches: ['Sunset arches', '#f3e9dc', ['#c96f4a', '#e0a46b', '#ead2a8', '#7d9a8c'], '#4a2f27'],
    grid: ['Minimal grid', '#ffffff', ['#193d48', '#d5e1de', '#193d48', '#193d48'], '#193d48'],
    botanical: ['Botanical', '#eef4f0', ['#3f6f5a', '#7fa58f', '#b7cfc0', '#5d8f77'], '#24463a'],
    stripes: ['Pastel stripes', '#fbf6ee', ['#e8b4a0', '#a9c5c0', '#f1d6a6', '#c7b8d8'], '#3a3550'],
    waves: ['Ocean waves', '#13344a', ['#2f6c8f', '#4f8fb0', '#8cc0d6', '#d4e9f0'], '#ffffff']
  };
  var SIZES = { letter: ['US Letter, 8.5 × 11 in', 8.5, 11], a4: ['A4, 210 × 297 mm', 8.268, 11.693], half: ['Half Letter, 5.5 × 8.5 in', 5.5, 8.5], a5: ['A5, 148 × 210 mm', 5.827, 8.268], classic: ['7 × 9.25 in disc planner', 7, 9.25], personal: ['Personal rings, 95 × 171 mm', 3.74, 6.732] };
  function rng(seed) { return function () { seed = (seed + 0x6D2B79F5) | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function r1(n) { return Math.round(n * 10) / 10; }
  var DRAW = {
    terrazzo: function (w, h, c) {
      var r = rng(2027), o = '';
      for (var i = 0; i < w * h / 1500; i++) {
        var x = r() * w, y = r() * h, z = w * (.008 + r() * .022), n = 5 + Math.floor(r() * 3), a = r() * 6.28, p = [];
        for (var k = 0; k < n; k++) { var q = z * (.6 + r() * .5); p.push(r1(x + q * Math.cos(a + k * 6.283 / n)) + ',' + r1(y + q * Math.sin(a + k * 6.283 / n))); }
        o += '<polygon points="' + p.join(' ') + '" fill="' + c[Math.floor(r() * 4)] + '"/>';
      } return o;
    },
    arches: function (w, h, c, bg) { var o = '', R = w * .62; for (var i = 0; i < 8; i++) o += '<circle cx="' + w / 2 + '" cy="' + h + '" r="' + r1(R - i * R / 8) + '" fill="' + (i === 7 ? bg : c[i % 4]) + '"/>'; return o; },
    grid: function (w, h, c) { var o = '', s = w / 24, x; for (x = 0; x <= w + 1; x += s) o += '<path d="M' + r1(x) + ' 0V' + h + '"/>'; for (x = 0; x <= h; x += s) o += '<path d="M0 ' + r1(h - x) + 'H' + w + '"/>'; return '<g stroke="' + c[1] + '" stroke-width=".7">' + o + '</g><rect y="' + r1(h * .92) + '" width="' + w + '" height="' + r1(h * .08) + '" fill="' + c[0] + '"/>'; },
    botanical: function (w, h, c) {
      var r = rng(7), o = '';
      [[.1, 1.02, 62, .55], [.85, 1.03, 112, .55], [.5, 1.05, 88, .38]].forEach(function (q) {
        var a = q[2] * Math.PI / 180, X = q[0] * w, Y = q[1] * h, L = h * q[3], ex = X + L * Math.cos(a), ey = Y - L * Math.sin(a);
        o += '<path d="M' + r1(X) + ' ' + r1(Y) + 'L' + r1(ex) + ' ' + r1(ey) + '" stroke="' + c[0] + '" stroke-width="2"/>';
        for (var i = 1; i < 9; i++) [48, -48].forEach(function (d) {
          var t = i / 9, l = w * .11 * (1 - t * .5);
          o += '<path transform="translate(' + r1(X + (ex - X) * t) + ' ' + r1(Y + (ey - Y) * t) + ') rotate(' + -(q[2] + d) + ')" d="M0 0C' + [l * .3, l * .22, l * .7, l * .22, l, 0].map(r1).join(' ') + 'C' + [l * .7, -l * .22, l * .3, -l * .22, 0, 0].map(r1).join(' ') + 'Z" fill="' + c[Math.floor(r() * 4)] + '"/>';
        });
      }); return o;
    },
    stripes: function (w, h, c) { var o = '', b = w / 9, i = 0; for (var x = -w * 1.5; x < w * 1.5; x += b) o += '<rect x="' + r1(x) + '" y="' + -h * 1.5 + '" width="' + r1(b * .62) + '" height="' + h * 3 + '" fill="' + c[i++ % 4] + '"/>'; return '<g transform="translate(' + w / 2 + ' ' + h / 2 + ') rotate(-32)">' + o + '</g>'; },
    waves: function (w, h, c) { return c.map(function (col, k) { var p = 'M0 ' + h, b = h * (.34 - k * .075); for (var i = 0; i <= 50; i++) p += 'L' + r1(w * i / 50) + ' ' + r1(h - b - h * .025 * Math.sin(i / 50 * 9.4248 + k)); return '<path d="' + p + 'L' + w + ' ' + h + 'Z" fill="' + col + '"/>'; }).join(''); }
  };
  function color(v, d) { return /^#[0-9a-f]{6}$/i.test(v) ? v : d; }
  function svg(s) {
    var d = DESIGNS[s.design] || DESIGNS.terrazzo, z = SIZES[s.size] || SIZES.letter, w = 850, h = Math.round(850 * z[2] / z[1]);
    var bg = color(s.bg, d[1]), ink = color(s.ink, d[3]), c = [s.c1, s.c2, s.c3, s.c4].map(function (v, i) { return color(v, d[2][i]); });
    var lum = [1, 3, 5].reduce(function (t, i, k) { return t + parseInt(ink.substr(i, 2), 16) * [.299, .587, .114][k]; }, 0), plate = lum > 150 ? '#13344a' : '#ffffff';
    var pw = w * .74, ph = h * .34, px = w * .13, py = h * .2, title = s.title || ' ', size = Math.min(w * .17, pw * .88 / Math.max(1, title.length) / .58), sub = s.sub.toUpperCase(), ss = Math.min(w * .04, pw * .88 / Math.max(1, sub.length) / .78);
    function text(y, f, t, x) { return '<text x="' + w / 2 + '" y="' + r1(y) + '" text-anchor="middle" font-size="' + r1(f) + '" fill="' + ink + '" ' + x + '>' + esc(t) + '</text>'; }
    return { w: z[1], h: z[2], vw: w, vh: h, svg: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + w + ' ' + h + '" width="100%" height="100%" role="img" aria-label="' + esc(title) + ' planner cover, ' + d[0] + '" style="display:block"><rect width="' + w + '" height="' + h + '" fill="' + bg + '"/>' + (DRAW[s.design] || DRAW.terrazzo)(w, h, c, bg) +
      '<rect x="' + r1(px) + '" y="' + r1(py) + '" width="' + r1(pw) + '" height="' + r1(ph) + '" rx="17" fill="' + plate + '" stroke="' + ink + '" stroke-width="2"/>' + text(py + ph * .45, size, title, 'font-family="Georgia,serif" font-weight="700"') + text(py + ph * .62, ss, sub, 'font-family="Arial,sans-serif" letter-spacing="2"') +
      (s.name ? text(py + ph * .85, Math.min(w * .045, pw * .88 / s.name.length / .55), s.name, 'font-family="Georgia,serif" font-style="italic"') : s.line ? '<text x="' + r1(px + pw * .08) + '" y="' + r1(py + ph * .8) + '" font-family="Arial,sans-serif" font-size="20" fill="' + ink + '">This planner belongs to</text><path d="M' + r1(px + pw * .08) + ' ' + r1(py + ph * .92) + 'H' + r1(px + pw * .92) + '" stroke="' + ink + '" stroke-width="1.5"/>' : '') + '</svg>' };
  }
  function recolor(s) { var d = DESIGNS[s.design] || DESIGNS.terrazzo; s.bg = d[1]; s.ink = d[3]; d[2].forEach(function (c, i) { s['c' + (i + 1)] = c; }); }
  T.tools['printable-planner-covers-2027'] = {
    title: 'Design your planner cover',
    lead: 'Pick a design, put your own title and name on it, change the colors and print it in the size of your planner.',
    printLabel: 'Print the cover', DESIGNS: DESIGNS, SIZES: SIZES, svg: svg,
    defaults: function () { var s = { design: 'terrazzo', title: '2027', sub: 'Planner', name: '', line: true, size: 'letter', paper: 'letter' }; recolor(s); return s; },
    shape: function () { return this.defaults(); },
    repair: function (s) { if (!DESIGNS[s.design]) s.design = 'terrazzo'; if (!SIZES[s.size]) s.size = 'letter'; if (s.paper !== 'a4') s.paper = 'letter'; },
    example: function () { var s = this.defaults(); s.design = 'botanical'; recolor(s); s.sub = 'Lesson planner'; s.name = 'Ms. Rivera, Room 12'; s.size = 'a5'; return s; },
    changed: function (s, m) { if (m === 'design') recolor(s); },
    view: function (s) {
      return '<div class="tt-grid">' + T.sel(s, 'Design', 'design', Object.keys(DESIGNS).map(function (k) { return [k, DESIGNS[k][0]]; }), { 'data-r': 1 }) + T.f(s, 'Title', 'title', 'text', { maxlength: 24 }) + T.f(s, 'Line under the title', 'sub', 'text', { maxlength: 40 }) + T.f(s, 'Your name', 'name', 'text', { maxlength: 40 }) + '</div>' +
        T.f(s, 'Leave a line to write a name by hand if the name box is empty', 'line', 'check') +
        '<div class="tt-grid">' + T.sel(s, 'Cover size', 'size', Object.keys(SIZES).map(function (k) { return [k, SIZES[k][0]]; })) + T.sel(s, 'Paper in your printer', 'paper', [['letter', 'US Letter'], ['a4', 'A4']]) + '</div>' +
        '<div class="tt-grid" style="grid-template-columns:repeat(auto-fit,minmax(105px,1fr))">' + [['Background', 'bg'], ['Text', 'ink'], ['Color 1', 'c1'], ['Color 2', 'c2'], ['Color 3', 'c3'], ['Color 4', 'c4']].map(function (c) { return T.f(s, c[0], c[1], 'color'); }).join('') + '</div>' +
        '<div class="tt-bar">' + T.btn('Reset colors', 'recolor') + T.btn('Download as image (PNG)', 'png') + '</div><p class="tt-hint">The PNG works as a cover in GoodNotes, Notability and other note apps.</p><div data-out="fit"></div>';
    },
    outs: function (s) { var z = SIZES[s.size] || SIZES.letter, p = SIZES[s.paper] || SIZES.letter; return { fit: z[1] > p[1] + .01 || z[2] > p[2] + .01 ? '<div class="tt-warn">This cover is larger than the paper, so it prints slightly smaller to fit.</div>' : '' }; },
    actions: {
      recolor: function (s) { recolor(s); },
      png: function (s, _, api) {
        var c = svg(s), img = new Image(), k = 2;
        img.onload = function () {
          var v = document.createElement('canvas'); v.width = c.vw * k; v.height = c.vh * k; v.getContext('2d').drawImage(img, 0, 0, v.width, v.height);
          v.toBlob(function (b) { if (b) { api.download('planner-cover.png', 'image/png', b); api.say('Cover image downloaded.'); } else api.say('This browser could not make the image. Print to PDF instead.'); }, 'image/png');
        };
        img.onerror = function () { api.say('This browser could not make the image. Print to PDF instead.'); };
        img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(c.svg.replace('width="100%" height="100%"', 'width="' + c.vw * k + '" height="' + c.vh * k + '"'));
        return false;
      }
    },
    sheet: function (s) {
      var c = svg(s), p = SIZES[s.paper] || SIZES.letter, k = Math.min(1, p[1] / c.w, p[2] / c.h), w = c.w * k, h = c.h * k, x = (p[1] - w) / 2, y = (p[2] - h) / 2;
      var trim = x > .2 && y > .2 ? [[x, y - .18, 0, .13], [x + w, y - .18, 0, .13], [x, y + h + .05, 0, .13], [x + w, y + h + .05, 0, .13], [x - .18, y, .13, 0], [x - .18, y + h, .13, 0], [x + w + .05, y, .13, 0], [x + w + .05, y + h, .13, 0]].map(function (m) { return '<i style="position:absolute;left:' + m[0] + 'in;top:' + m[1] + 'in;width:' + m[2] + 'in;height:' + m[3] + 'in;border:solid #555;border-width:' + (m[2] ? '1px 0 0' : '0 0 0 1px') + '"></i>'; }).join('') : '';
      return { page: 'size:' + (s.paper === 'a4' ? 'A4' : '8.5in 11in') + ';margin:0', html: '<div class="tt-page" style="width:' + p[1] + 'in;height:' + (p[2] - .01) + 'in"><div style="position:absolute;left:' + x + 'in;top:' + y + 'in;width:' + w + 'in;height:' + h + 'in;overflow:hidden">' + c.svg + '</div>' + trim + '</div>' };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

/* Price tag maker: hang tags, consignment tags and 30-per-sheet labels from one item list. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var LAYOUT = {
    hang: { w: 3.5, h: 2, cols: 2, rows: 5, left: .75, top: .5, px: 3.5, py: 2, name: 'Hang tags' },
    consign: { w: 3.75, h: 2.5, cols: 2, rows: 4, left: .5, top: .5, px: 3.75, py: 2.5, name: 'Consignment tags' },
    label: { w: 2.625, h: 1, cols: 3, rows: 10, left: .1875, top: .5, px: 2.75, py: 1, name: 'Price labels' }
  };
  function layout(s) { return LAYOUT[s.type] || LAYOUT.hang; }
  function blank() { return { name: '', detail: '', sku: '', price: '', sale: '', qty: '1', consignor: '', date: '' }; }
  function copies(it) { var q = num(it.qty); return q == null ? 1 : Math.max(0, Math.min(300, Math.floor(q))); }
  function filled(it) { return !!(it.name || it.price || it.sku); }
  function tags(s) {
    var out = [];
    s.items.filter(filled).forEach(function (it) { for (var i = 0; i < copies(it) && out.length < 1500; i++) out.push(it); });
    return out;
  }
  function skip(s) { var L = layout(s); return Math.max(0, Math.min(L.cols * L.rows - 1, Math.floor(num(s.skip) || 0))); }
  function steps(s, it) {
    var price = num(it.price);
    return [[s.d1, s.p1], [s.d2, s.p2]].filter(function (x) { return num(x[0]) > 0 && num(x[1]) > 0 && num(x[1]) <= 100; }).map(function (x) {
      var days = Math.round(num(x[0]));
      return { days: days, pct: num(x[1]), price: price == null ? null : T.cents(price * (1 - num(x[1]) / 100)), from: it.date ? T.addDays(it.date, days) : '' };
    });
  }
  function onSale(it) { var p = num(it.price), n = num(it.sale); return p != null && n != null && n < p; }
  function tag(s, it) {
    var cur = s.cur, price = it.price === '' ? '' : T.money(num(it.price), cur), c = esc(s.color), L = layout(s);
    var sub = [it.detail, it.sku].filter(Boolean).map(esc).join(' &middot; ');
    var box = 'position:absolute;box-sizing:border-box;width:' + L.w + 'in;height:' + L.h + 'in;overflow:hidden;';
    if (s.type === 'label') return [box + 'padding:.1in .14in;text-align:center;display:flex;flex-direction:column;justify-content:center;border-radius:.06in;' + (s.lines ? 'outline:1px dotted #c9d6d3;outline-offset:-1px;' : ''),
      (it.name ? '<div style="font-size:11px;font-weight:600;max-height:28px;overflow:hidden">' + esc(it.name) + '</div>' : '') +
      '<div style="font-size:23px;font-weight:800;line-height:1.15;color:' + c + '">' + (onSale(it) ? '<s style="font-size:13px;font-weight:500;color:#5c6f75">' + price + '</s> ' + T.money(num(it.sale), cur) : price) + '</div>' +
      (sub ? '<div style="font-size:9px;color:#4c6068;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + sub + '</div>' : '')];
    var cut = s.lines ? 'border:1px dashed #9fb3ad;' : '';
    if (s.type === 'consign') {
      var md = steps(s, it).map(function (x) {
        return '<div>&#9744; ' + (x.from ? 'From ' + T.date(x.from, 'short') : 'After ' + x.days + ' days') + ': &minus;' + x.pct + '%' + (x.price == null ? '' : ' = <b>' + T.money(x.price, cur) + '</b>') + '</div>';
      }).join('');
      return [box + cut, '<div style="background:' + c + ';color:#fff;font-size:11px;font-weight:700;padding:4px 9px;display:flex;justify-content:space-between;gap:8px"><span>' + (esc(s.shop) || 'CONSIGNMENT') + '</span><span style="font-weight:500;white-space:nowrap">' + (it.date ? 'In ' + T.date(it.date) : 'Date in ________') + '</span></div>' +
        '<div style="padding:6px 9px;font-size:11px"><div style="font-size:13px;font-weight:700;max-height:34px;overflow:hidden">' + esc(it.name) + '</div><div>' + esc(it.detail) + '</div><div>Consignor <b>' + (esc(it.consignor) || '______') + '</b> &nbsp; Item <b>' + (esc(it.sku) || '______') + '</b></div>' +
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-top:5px"><div style="font-size:23px;font-weight:800;color:' + c + '">' + price + '</div><div style="font-size:9.5px;line-height:1.5">' + md + '</div></div></div>' +
        '<div style="position:absolute;left:0;right:0;bottom:0;height:.66in;box-sizing:border-box;border-top:1px dotted #7f9691;padding:5px 9px;font-size:9.5px;line-height:1.9;color:#33474f">STORE STUB &nbsp; Consignor <b>' + (esc(it.consignor) || '______') + '</b> &nbsp; Item <b>' + (esc(it.sku) || '______') + '</b><br>Sold ' + esc(cur) + '________ &nbsp; Date ________ &nbsp; Split ____ / ____ %</div>'];
    }
    var sale = onSale(it), head = sale ? '#b4532f' : c;
    return [box + cut, '<i style="position:absolute;left:.13in;top:.93in;width:.14in;height:.14in;border:1px solid #7f9691;border-radius:50%;box-sizing:border-box"></i>' +
      '<div style="position:absolute;left:.42in;right:.14in;top:.13in;bottom:.12in;display:flex;flex-direction:column"><div style="background:' + head + ';color:#fff;font-size:11px;font-weight:700;padding:4px 8px;display:flex;justify-content:space-between"><span>' + (esc(s.shop) || '&nbsp;') + '</span>' + (sale ? '<span>SALE</span>' : '') + '</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:8px;max-height:40px;overflow:hidden">' + esc(it.name) + '</div><div style="font-size:11px;color:#33474f;margin-top:2px">' + esc(it.detail) + '</div><div style="font-size:10px;color:#4c6068;margin-top:2px">' + esc(it.sku) + '</div>' +
      '<div style="margin-top:auto;font-size:25px;line-height:1.1;font-weight:800;color:' + head + '">' + (sale ? '<s style="font-size:14px;font-weight:500;color:#5c6f75">' + price + '</s> ' + T.money(num(it.sale), cur) : price) + '</div></div>'];
  }
  T.tools['price-tag-template'] = {
    title: 'Make your price tags',
    lead: 'Type your items and prices, choose a tag style, and print finished tags. Sale prices, markdown dates and the number of sheets are worked out for you.',
    printLabel: 'Print the tags',
    LAYOUT: LAYOUT, tags: tags, steps: steps,
    defaults: function () { return { type: 'hang', shop: '', cur: '$', color: '#193d48', lines: true, skip: '0', d1: '30', p1: '25', d2: '60', p2: '50', items: [blank(), blank(), blank()] }; },
    shape: function () { var d = this.defaults(); d.items = [blank()]; return d; },
    blank: blank,
    repair: function (s) { if (!LAYOUT[s.type]) s.type = 'hang'; if (!/^#[0-9a-f]{6}$/i.test(s.color)) s.color = '#193d48'; s.cur = s.cur.slice(0, 4); if (!s.items.length) s.items.push(blank()); },
    example: function () {
      var s = this.defaults(); s.shop = 'Willow Lane';
      s.items = [['Linen midi dress', 'Size M, sage', 'DR-LIN-SG-M', '68', '', '4', 'C-104', '2027-01-04'], ['Denim jacket', 'Size L, indigo', 'JK-DEN-IN-L', '84', '', '3', 'C-104', '2027-01-04'], ['Knit cardigan', 'Size S, oat', 'CD-KNT-OT-S', '56', '42', '3', 'C-221', '2027-01-11']].map(function (r) {
        return { name: r[0], detail: r[1], sku: r[2], price: r[3], sale: r[4], qty: r[5], consignor: r[6], date: r[7] };
      });
      return s;
    },
    view: function (s) {
      var con = s.type === 'consign', price = { min: 0 };
      var cols = [['Item', 'name', 'text', { wide: 1, maxlength: 80 }], ['Size / color', 'detail', 'text', { maxlength: 60 }], [con ? 'Item number' : 'SKU', 'sku', 'text', { maxlength: 40 }], ['Price', 'price', 'number', price]]
        .concat(con ? [['Consignor number', 'consignor', 'text', { maxlength: 20 }], ['Date in', 'date', 'date']] : [['Sale price', 'sale', 'number', price]], [['Copies', 'qty', 'number', { min: 0, max: 300, step: 1 }]]);
      return '<h3>1. Choose the tag</h3><div class="tt-grid">' +
        T.sel(s, 'Tag style', 'type', [['hang', 'Hang tags, 3.5 × 2 in (10 per page)'], ['consign', 'Consignment tags with stub (8 per page)'], ['label', 'Sticky labels, 1 × 2⅝ in (30 per page)']], { 'data-r': 1 }) +
        T.f(s, 'Shop name on the tag', 'shop', 'text', { maxlength: 30 }) + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 4 }) + T.f(s, 'Tag color', 'color', 'color') + '</div>' +
        (con ? '<div class="tt-grid">' + T.f(s, 'First markdown after (days)', 'd1', 'number', { min: 0, step: 1 }) + T.f(s, 'First markdown %', 'p1', 'number', { min: 0, max: 100 }) + T.f(s, 'Second markdown after (days)', 'd2', 'number', { min: 0, step: 1 }) + T.f(s, 'Second markdown % off the original price', 'p2', 'number', { min: 0, max: 100 }) + '</div>' : '') +
        '<h3>2. Add your items</h3>' + T.rows(s, 'items', con ? '1.6fr 1.2fr 1fr .8fr .9fr 1.2fr .7fr' : '2fr 1.3fr 1.3fr .9fr .9fr .7fr', cols, 'Add item') +
        '<details><summary>Paste a list from Excel or Google Sheets</summary><p class="tt-hint">Copy columns in this order: item, size/color, ' + (con ? 'item number, price, consignor number, date in (YYYY-MM-DD), copies' : 'SKU, price, sale price, copies') + '. Leave a column empty if you do not use it.</p><label>Pasted rows<textarea id="tt-paste" rows="4"></textarea></label><div class="tt-bar">' + T.btn('Add these rows', 'paste') + '</div></details>' +
        '<div class="tt-bar">' + T.btn('Fill with yard sale prices ($0.25 to $20)', 'yard') + '</div>' +
        '<h3>3. Check and print</h3><div class="tt-grid">' + T.f(s, s.type === 'label' ? 'Labels already used on the first sheet' : 'Spaces to skip on the first page', 'skip', 'number', { min: 0, step: 1 }) + T.f(s, s.type === 'label' ? 'Show label outlines (turn off for real label sheets)' : 'Print cutting lines', 'lines', 'check') + '</div><div data-out="sum"></div>';
    },
    outs: function (s) {
      var L = layout(s), n = tags(s).length, per = L.cols * L.rows, bad = [];
      s.items.forEach(function (it, i) {
        if (!filled(it)) return;
        var who = it.name || 'Row ' + (i + 1);
        if (num(it.price) == null) bad.push(who + ': add a price.');
        if (s.type !== 'consign' && num(it.sale) != null && num(it.price) != null && num(it.sale) >= num(it.price)) bad.push(who + ': the sale price is not lower than the price, so it prints as a regular tag.');
      });
      var off = s.type === 'consign' ? [] : s.items.filter(onSale);
      return { sum: T.stats([['tags to print', T.int(n)], ['sheets of paper', n ? Math.ceil((n + skip(s)) / per) : 0], [L.name + ' per sheet', per]]) +
        (off.length ? '<p class="tt-hint">' + off.map(function (it) { return esc(it.name || it.sku || 'Item') + ' is ' + Math.round((1 - num(it.sale) / num(it.price)) * 100) + '% off'; }).join(' &middot; ') + '</p>' : '') + T.warn(bad) };
    },
    check: function (s) { return tags(s).length ? '' : 'Add at least one item with a name or price first.'; },
    actions: {
      paste: function (s, _, api) {
        var con = s.type === 'consign', rows = T.parseCells(api.root.querySelector('#tt-paste').value);
        if (rows.length && num(rows[0][3]) == null && /price/i.test(rows[0].join(' '))) rows.shift();
        if (!rows.length) { api.say('Paste some rows first.'); return false; }
        var add = rows.slice(0, 500).map(function (r) {
          var it = blank(); function n(v) { v = num(v); return v == null ? '' : String(v); }
          it.name = r[0] || ''; it.detail = r[1] || ''; it.sku = r[2] || ''; it.price = n(r[3]);
          if (con) { it.consignor = r[4] || ''; it.date = T.ms(r[5]) == null ? '' : r[5]; it.qty = n(r[6]) || '1'; } else { it.sale = n(r[4]); it.qty = n(r[5]) || '1'; }
          return it;
        });
        s.items = s.items.filter(filled).concat(add).slice(0, 500); api.say(add.length + (add.length === 1 ? ' row added.' : ' rows added.'));
      },
      yard: function (s) {
        s.type = 'label';
        s.items = s.items.filter(filled).concat(['0.25', '0.50', '1', '2', '3', '5', '8', '10', '15', '20'].map(function (p) { var it = blank(); it.price = p; it.qty = '3'; return it; })).slice(0, 500);
      }
    },
    sheet: function (s) {
      var L = layout(s), per = L.cols * L.rows, list = tags(s), first = skip(s), pages = [], real = list.length;
      if (!real) { list = [s.items[0] || blank()]; }
      for (var i = 0; i < list.length; i++) {
        var pos = i + first, pg = Math.floor(pos / per), k = pos % per, t = tag(s, list[i]);
        pages[pg] = (pages[pg] || '') + '<div style="' + t[0] + 'left:' + (L.left + (k % L.cols) * L.px) + 'in;top:' + (L.top + Math.floor(k / L.cols) * L.py) + 'in">' + t[1] + '</div>';
      }
      return { page: 'size:8.5in 11in;margin:0', html: pages.map(function (p) { return '<div class="tt-page" style="width:8.5in;height:10.99in">' + p + '</div>'; }).join('') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

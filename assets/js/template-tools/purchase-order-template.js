/* Purchase order maker: line amounts, tax, shipping and total on a printable order. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var HEAD = [['PO number', 'no'], ['Issue date', 'date', 'date'], ['Requested delivery', 'need', 'date'], ['Payment terms', 'terms'], ['Supplier quote reference', 'quote'], ['Ordered by', 'by']], WHO = [['Buyer name and address', 'buyer'], ['Supplier name and address', 'supplier'], ['Ship to', 'ship']];
  function line() { return { sku: '', item: '', qty: '', unit: 'each', price: '' }; }
  function amount(l) { return T.cents((num(l.qty) || 0) * (num(l.price) || 0)); }
  function active(l) { return l.item.trim() || l.sku.trim() || l.qty !== '' || l.price !== ''; }
  function totals(s) {
    var sub = T.cents(s.lines.reduce(function (t, l) { return t + amount(l); }, 0)), disc = Math.min(sub, Math.max(0, num(s.discount) || 0)), tax = T.cents((sub - disc) * Math.max(0, num(s.tax) || 0) / 100), ship = Math.max(0, num(s.shipping) || 0);
    return { sub: sub, discount: disc, tax: tax, shipping: ship, total: T.cents(sub - disc + tax + ship) };
  }
  function problems(s) {
    var w = []; s.lines.filter(active).forEach(function (l, i) { var n = l.item || 'Line ' + (i + 1); if (!l.item.trim()) w.push(n + ': add a description.'); if (!(num(l.qty) > 0)) w.push(n + ': enter a quantity above zero.'); if (num(l.price) == null || num(l.price) < 0) w.push(n + ': enter a unit price.'); });
    if (num(s.discount) > totals(s).sub) w.push('The discount is larger than the goods total.'); return w;
  }
  T.tools['purchase-order-template'] = {
    title: 'Make a purchase order', lead: 'Fill in the supplier and the items. Line amounts, tax and the order total are added up as you type, and you print the finished order or save it as a PDF to send.',
    printLabel: 'Print the purchase order', totals: totals, problems: problems,
    defaults: function () { return { no: '', date: '', need: '', terms: '', quote: '', by: '', buyer: '', supplier: '', ship: '', cur: '$', discount: '', tax: '', shipping: '', notes: '', lines: [line(), line(), line()] }; },
    shape: function () { var d = this.defaults(); d.lines = [line()]; return d; }, blank: line,
    repair: function (s) { if (!s.lines.length) s.lines.push(line()); },
    example: function () { return Object.assign(this.defaults(), { no: 'PO-2027-001', date: '2027-01-05', need: '2027-01-15', terms: 'Net 30', by: 'A. Buyer', buyer: 'Example Workshop (fictional)\n12 Mill Street', supplier: 'Example Filter Supply (fictional)\n80 Dock Road', ship: 'Example Workshop, receiving door', shipping: '8', notes: 'Quote this PO number on the invoice and packing slip.', lines: [{ sku: 'FLT-10', item: 'Replacement filter', qty: '20', unit: 'each', price: '3.50' }] }); },
    view: function (s) {
      return '<h3>1. Order details</h3><div class="tt-grid">' + HEAD.map(function (f) { return T.f(s, f[0], f[1], f[2] || 'text', { maxlength: 100 }); }).join('') + T.f(s, 'Currency sign', 'cur', 'text', { maxlength: 5 }) + '</div><div class="tt-grid">' + WHO.map(function (f) { return T.f(s, f[0], f[1], 'area'); }).join('') + '</div><h3>2. Items</h3>' +
        T.rows(s, 'lines', '1fr 2.2fr .8fr .8fr 1fr', [['SKU', 'sku', 'text', { maxlength: 40 }], ['Description', 'item', 'text', { wide: 1, maxlength: 120 }], ['Quantity', 'qty', 'number', { min: 0 }], ['Unit', 'unit', 'text', { maxlength: 20 }], ['Unit price', 'price', 'number', { min: 0 }]], 'Add item') +
        '<h3>3. Totals and notes</h3><div class="tt-grid">' + T.f(s, 'Discount amount', 'discount', 'number', { min: 0 }) + T.f(s, 'Tax % on goods', 'tax', 'number', { min: 0 }) + T.f(s, 'Shipping', 'shipping', 'number', { min: 0 }) + '</div>' + T.f(s, 'Notes to the supplier', 'notes', 'area') + '<div data-out="sum"></div>';
    },
    outs: function (s) { var t = totals(s), m = function (n) { return T.money(n, s.cur); }; return { sum: T.stats([['goods', m(t.sub)], ['tax', m(t.tax)], ['order total', m(t.total)]]) + T.warn(problems(s)) }; },
    check: function (s) { return !s.no || !s.supplier || !s.lines.some(active) ? 'Before printing, add a PO number, the supplier and at least one item.' : problems(s)[0] || ''; },
    csv: function (s) { return [['PO number', 'SKU', 'Description', 'Quantity', 'Unit', 'Unit price', 'Amount']].concat(s.lines.filter(active).map(function (l) { return [s.no, l.sku, l.item, l.qty, l.unit, l.price, amount(l).toFixed(2)]; })); },
    sheet: function (s) {
      var t = totals(s), m = function (n) { return esc(T.money(n, s.cur)); };
      return { page: 'margin:12mm', html: T.doc('<h3>Purchase order ' + esc(s.no) + '</h3><table><tbody><tr>' + WHO.map(function (f) { return '<td style="width:33%;height:64px"><b>' + f[0].replace(' name and address', '') + '</b><br><span style="white-space:pre-line">' + esc(s[f[1]]) + '</span></td>'; }).join('') + '</tr></tbody></table><p>' + HEAD.slice(1).filter(function (f) { return s[f[1]]; }).map(function (f) { return f[0] + ': <b>' + (f[2] ? T.date(s[f[1]]) : esc(s[f[1]])) + '</b>'; }).join(' &middot; ') + '</p>' +
        T.table(['SKU', 'Description', 'Quantity', 'Unit', 'Unit price', 'Amount'], (s.lines.some(active) ? s.lines.filter(active) : s.lines).map(function (l) { return [esc(l.sku) || '&nbsp;', esc(l.item), esc(l.qty), esc(l.unit), l.price === '' ? '' : m(num(l.price)), active(l) ? m(amount(l)) : '']; }), [2, 4, 5]) +
        '<div class="keep"><table style="width:46%;margin:10px 0 10px auto"><tbody>' + [['Goods', t.sub, 1], ['Discount', -t.discount, t.discount], ['Tax (' + (num(s.tax) || 0) + '%)', t.tax, t.tax], ['Shipping', t.shipping, t.shipping]].filter(function (r) { return r[2]; }).map(function (r) { return '<tr><td>' + r[0] + '</td><td class="n">' + m(r[1]) + '</td></tr>'; }).join('') + '<tr><td><b>Total</b></td><td class="n"><b>' + m(t.total) + '</b></td></tr></tbody></table>' + (s.notes ? '<p><b>Notes:</b> ' + esc(s.notes) + '</p>' : '') + '<p style="margin-top:22px">Approved by: ______________________________ &nbsp; Date: ______________</p></div>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

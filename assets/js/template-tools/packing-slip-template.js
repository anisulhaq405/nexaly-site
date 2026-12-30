/* Packing slip maker: quantity still open per line, and the next slip of a split order. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var HEAD = [['Slip number', 'slip'], ['Order number', 'order'], ['Ship date', 'date', 'date'], ['Parcel (for example 1 of 2)', 'parcel'], ['Carrier', 'carrier'], ['Tracking number', 'tracking']];
  function line() { return { sku: '', item: '', unit: 'each', ordered: '', prior: '', cancelled: '', now: '' }; }
  function active(l) { return l.item.trim() || l.sku.trim() || l.ordered !== '' || l.now !== ''; }
  function open(l) { // null when the quantities cannot be right
    var q = [l.ordered, l.prior, l.cancelled, l.now].map(function (v) { return v === '' ? 0 : num(v); });
    if (q.some(function (v) { return v == null || v < 0; }) || !(q[0] > 0)) return null;
    var left = Number((q[0] - q[1] - q[2] - q[3]).toFixed(6)); return left < 0 ? null : left;
  }
  function problems(s) { return s.lines.filter(active).filter(function (l) { return open(l) == null; }).map(function (l) { return (l.item || l.sku || 'A line') + ': ' + (num(l.ordered) > 0 ? 'shipped and cancelled add up to more than was ordered.' : 'enter the quantity ordered.'); }); }
  T.tools['packing-slip-template'] = {
    title: 'Make a packing slip', lead: 'List what is in the parcel. The quantity still to come is worked out for each item, and one button starts the next slip when an order ships in parts.',
    printLabel: 'Print the packing slip', open: open, problems: problems,
    defaults: function () { return { slip: '', order: '', date: '', parcel: '', carrier: '', tracking: '', from: '', to: '', notes: '', lines: [line(), line(), line()] }; },
    shape: function () { var d = this.defaults(); d.lines = [line()]; return d; }, blank: line,
    repair: function (s) { if (!s.lines.length) s.lines.push(line()); },
    example: function () { return Object.assign(this.defaults(), { slip: 'PS-1023-A', order: 'ORD-1023', date: '2027-01-11', parcel: '1 of 1', from: 'Example Workshop (fictional)\n12 Mill Street', to: 'Sample Customer (fictional)\n4 Hill Avenue', notes: 'The remaining filters follow in a second parcel.', lines: [{ sku: 'FLT-10', item: 'Replacement filter', unit: 'each', ordered: '20', prior: '0', cancelled: '0', now: '12' }, { sku: 'CLP-02', item: 'Mounting clip', unit: 'each', ordered: '4', prior: '0', cancelled: '0', now: '4' }] }); },
    view: function (s) {
      var n = { min: 0 };
      return '<h3>1. Shipment</h3><div class="tt-grid">' + HEAD.map(function (f) { return T.f(s, f[0], f[1], f[2] || 'text', { maxlength: 80 }); }).join('') + '</div><div class="tt-grid">' + T.f(s, 'Ship from', 'from', 'area') + T.f(s, 'Ship to', 'to', 'area') + '</div><h3>2. Items</h3>' +
        T.rows(s, 'lines', '1fr 1.8fr .8fr .8fr .9fr .9fr .8fr', [['SKU', 'sku', 'text', { maxlength: 40 }], ['Item', 'item', 'text', { wide: 1, maxlength: 120 }], ['Unit', 'unit', 'text', { maxlength: 20 }], ['Ordered', 'ordered', 'number', n], ['Shipped before', 'prior', 'number', n], ['Cancelled', 'cancelled', 'number', n], ['In this parcel', 'now', 'number', n]], 'Add item') + T.f(s, 'Note to the customer', 'notes', 'area') + '<div data-out="sum"></div><div class="tt-bar">' + T.btn('Start the next slip for what is still open', 'next') + '</div>';
    },
    outs: function (s) {
      var l = s.lines.filter(active), w = problems(s); if (!l.length) return { sum: '<p class="tt-hint">Add an item to see what is still to come.</p>' };
      var left = l.filter(function (x) { return open(x) > 0; }).length;
      return { sum: '<div class="tt-scroll">' + T.table(['Item', 'In this parcel', 'Still to come'], l.map(function (x) { var o = open(x); return [esc(x.item || x.sku), esc(x.now || '0') + ' ' + esc(x.unit), o == null ? '<span class="tt-late">Check quantities</span>' : o ? o + ' ' + esc(x.unit) : '<span class="tt-ok">Complete</span>']; })) + '</div>' + (w.length ? T.warn(w) : '<p class="tt-note">' + (left ? left + (left === 1 ? ' item is' : ' items are') + ' not complete after this parcel.' : 'This parcel completes the order.') + '</p>') };
    },
    actions: { next: function (s, _, api) {
      if (problems(s).length) { api.say('Fix the quantities first.'); return false; }
      var l = s.lines.filter(function (x) { return active(x) && open(x) > 0; }); if (!l.length) { api.say('Nothing is still open on this order.'); return false; }
      if (!confirm('Print or back up this slip first. Replace it with the next one?')) return false;
      s.lines = l.map(function (x) { var o = open(x); return Object.assign({}, x, { prior: String((num(x.prior) || 0) + (num(x.now) || 0)), now: String(o) }); });
      s.slip = ''; s.tracking = ''; s.date = ''; s.parcel = ''; api.say('Next slip started. Add a new slip number and check the quantities.');
    } },
    check: function (s) { return !s.slip || !s.order || !s.lines.some(active) ? 'Before printing, add a slip number, the order number and at least one item.' : problems(s)[0] || ''; },
    csv: function (s) { return [['Slip', 'Order', 'SKU', 'Item', 'Unit', 'Ordered', 'Shipped before', 'Cancelled', 'In this parcel', 'Still to come']].concat(s.lines.filter(active).map(function (l) { var o = open(l); return [s.slip, s.order, l.sku, l.item, l.unit, l.ordered, l.prior, l.cancelled, l.now, o == null ? '' : o]; })); },
    sheet: function (s) {
      return { page: 'margin:12mm', html: T.doc('<h3>Packing slip ' + esc(s.slip) + '</h3><table><tbody><tr>' + [['Ship from', s.from], ['Ship to', s.to]].map(function (f) { return '<td style="width:50%;height:64px"><b>' + f[0] + '</b><br><span style="white-space:pre-line">' + esc(f[1]) + '</span></td>'; }).join('') + '</tr></tbody></table><p>' + HEAD.slice(1).filter(function (f) { return s[f[1]]; }).map(function (f) { return f[0].replace(/ \(.*/, '') + ': <b>' + (f[2] ? T.date(s[f[1]]) : esc(s[f[1]])) + '</b>'; }).join(' &middot; ') + '</p>' +
        T.table(['SKU', 'Item', 'Unit', 'Ordered', 'Shipped before', 'In this parcel', 'Still to come'], (s.lines.some(active) ? s.lines.filter(active) : s.lines).map(function (l) { var o = active(l) ? open(l) : null; return [esc(l.sku) || '&nbsp;', esc(l.item), esc(l.unit), esc(l.ordered), esc(l.prior), '<b>' + esc(l.now) + '</b>', o == null ? '' : o]; }), [3, 4, 5, 6]) + (s.notes ? '<p>' + esc(s.notes) + '</p>' : '') + '<p style="margin-top:20px">Packed by: ____________________ &nbsp; Checked by: ____________________</p>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

/* Calibration certificate maker: works out error and pass/fail for each test point. */
(function (T) {
  'use strict';
  var esc = T.esc, num = T.num;
  var FIELDS = {
    head: [['Certificate number', 'no'], ['Laboratory name and address', 'lab', 'area'], ['Customer and contact', 'customer', 'area']],
    item: [['Instrument', 'item'], ['Manufacturer / model', 'model'], ['Serial / asset ID', 'serial'], ['Condition on receipt', 'condition'], ['Date received', 'received', 'date'], ['Date calibrated', 'calibrated', 'date'], ['Date issued', 'issued', 'date']],
    method: [['Method or procedure, with version', 'method'], ['Location, temperature and humidity', 'env'], ['Reference standards (ID, certificate number, due date)', 'standards', 'area']],
    sign: [['Calibrated by (name, title)', 'by'], ['Approved by (name, title)', 'approved']]
  };
  function blank(list) { return { nominal: '', found: '', left: '', tol: '' }; }
  function places(v) { var m = /\.(\d+)/.exec(String(v)); return m ? m[1].length : 0; }
  function judge(s, p) {
    var n = num(p.nominal), f = num(p.found), l = num(p.left), tol = num(p.tol === '' ? s.tol : p.tol), U = num(s.U) || 0;
    var dp = Math.min(8, Math.max(places(p.nominal), places(p.found), places(p.left)));
    var limit = tol == null ? null : Math.abs(tol) - (s.rule === 'guard' ? Math.abs(U) : 0);
    function side(v) {
      if (n == null || v == null) return null;
      var e = Number((v - n).toFixed(dp));
      return { err: e, text: (e > 0 ? '+' : '') + e.toFixed(dp), pass: limit == null ? null : Math.abs(e) <= limit + 1e-12 };
    }
    var found = side(f), left = l == null ? found : side(l);
    return { found: found, left: left, adjusted: l != null, tol: tol, limit: limit };
  }
  function summary(s) {
    var r = s.points.map(function (p) { return judge(s, p); }).filter(function (x) { return x.left; });
    return { count: r.length, noLimit: r.some(function (x) { return x.left.pass == null; }), fail: r.filter(function (x) { return x.left.pass === false; }).length, foundFail: r.filter(function (x) { return x.found && x.found.pass === false; }).length, pass: r.length > 0 && r.every(function (x) { return x.left.pass; }) };
  }
  function rule(s) {
    return s.rule === 'guard' ? 'Guarded acceptance: a result passes when the error is within the tolerance reduced by the expanded uncertainty.' : 'Simple acceptance: a result passes when the error is within the tolerance. The uncertainty is not subtracted.';
  }
  function word(p) { return p == null ? '&mdash;' : p ? 'Pass' : 'Fail'; }
  T.tools['calibration-certificate-template'] = {
    title: 'Fill in a calibration certificate',
    lead: 'Enter the instrument, standards and readings. The error and pass or fail result for every test point are worked out from your tolerance, then you print a finished certificate.',
    printLabel: 'Print the certificate', judge: judge, summary: summary,
    defaults: function () {
      var s = { unit: 'mm', tol: '', U: '', k: '2', rule: 'simple', trace: 'Results are traceable to national or international measurement standards through the reference standards listed above.', remarks: '', points: [blank(), blank(), blank()] };
      Object.keys(FIELDS).forEach(function (g) { FIELDS[g].forEach(function (f) { s[f[1]] = ''; }); }); return s;
    },
    shape: function () { var d = this.defaults(); d.points = [blank()]; return d; },
    blank: blank,
    repair: function (s) { if (!s.points.length) s.points.push(blank()); if (s.rule !== 'guard') s.rule = 'simple'; },
    example: function () {
      return Object.assign(this.defaults(), {
        no: 'CAL-2027-0142', lab: 'Northfield Fabrication Ltd., in-house metrology bench\n18 Mill Road, Springfield', customer: 'Northfield Fabrication Ltd., Assembly line 2 (internal)',
        item: 'Digital caliper, 0–150 mm, resolution 0.01 mm', model: 'Generic, model DC-150', serial: 'SN 22-0871 / Asset CAL-031', condition: 'Clean, jaws undamaged, battery replaced', received: '2027-01-11', calibrated: '2027-01-12', issued: '2027-01-12',
        method: 'In-house procedure WI-CAL-04 rev. C (outside jaws against gauge blocks)', env: 'Metrology bench, 20.1 °C ± 0.5 °C, 44% RH', standards: 'Gauge block set, grade 1, ID GB-07, calibration cert. LAB-55821, due 2027-06-30',
        unit: 'mm', tol: '0.03', U: '0.012', by: 'A. Moreno, Quality technician', approved: 'J. Patel, Quality manager', remarks: 'As-found readings at 100 mm and 150 mm were outside tolerance. The caliper was adjusted and rechecked.',
        points: [['0.00', '0.00', '0.00'], ['25.00', '25.01', '25.01'], ['50.00', '50.01', '50.01'], ['100.00', '100.04', '100.02'], ['150.00', '150.05', '150.02']].map(function (p) { return { nominal: p[0], found: p[1], left: p[2], tol: '' }; })
      });
    },
    view: function (s) {
      function group(g) { return '<div class="tt-grid">' + FIELDS[g].map(function (f) { return T.f(s, f[0], f[1], f[2] || 'text'); }).join('') + '</div>'; }
      return '<h3>1. Certificate, lab and customer</h3>' + group('head') + '<h3>2. Item calibrated</h3>' + group('item') + '<h3>3. Method and standards</h3>' + group('method') +
        '<h3>4. Results</h3><div class="tt-grid">' + T.f(s, 'Unit', 'unit', 'text', { maxlength: 12 }) + T.f(s, 'Tolerance (±) for all points', 'tol', 'number', { min: 0 }) + T.f(s, 'Expanded uncertainty U', 'U', 'number', { min: 0 }) + T.f(s, 'Coverage factor k', 'k', 'number', { min: 0 }) +
        T.sel(s, 'Pass / fail rule', 'rule', [['simple', 'Error within tolerance'], ['guard', 'Error within tolerance minus uncertainty']]) + '</div>' +
        T.rows(s, 'points', 'repeat(4,1fr)', [['Nominal', 'nominal', 'text', { inputmode: 'decimal' }], ['As found', 'found', 'text', { inputmode: 'decimal' }], ['As left (blank if not adjusted)', 'left', 'text', { inputmode: 'decimal' }], ['Own tolerance (optional)', 'tol', 'text', { inputmode: 'decimal' }]], 'Add test point') +
        '<div data-out="res"></div><h3>5. Statements and sign-off</h3><div class="tt-grid">' + T.f(s, 'Traceability statement', 'trace', 'area') + T.f(s, 'Remarks', 'remarks', 'area') + '</div>' + group('sign');
    },
    outs: function (s) {
      var sum = summary(s), rows = s.points.filter(function (p) { return judge(s, p).left; });
      var warn = [];
      if (sum.foundFail) warn.push(sum.foundFail + (sum.foundFail === 1 ? ' as-found reading was' : ' as-found readings were') + ' out of tolerance. Review the parts or work measured with this instrument since its last calibration.');
      if (sum.count && s.U === '') warn.push('Add the expanded uncertainty. A calibration certificate should state it.');
      if (s.rule === 'guard' && num(s.U) != null && s.points.some(function (p) { var l = judge(s, p).limit; return l != null && l < 0; })) warn.push('The uncertainty is larger than the tolerance, so no reading can pass with this rule.');
      return { res: sum.count ? T.stats([['test points', sum.count], ['overall result', sum.noLimit ? 'Add tolerance' : sum.pass ? 'Pass' : 'Fail'], ['as found out of tolerance', sum.foundFail]]) + '<div class="tt-scroll">' +
        T.table(['Nominal', 'As-found error', 'Final error', 'Result'], rows.map(function (p) { var j = judge(s, p); return [esc(p.nominal), j.found ? esc(j.found.text) : '&mdash;', esc(j.left.text), '<span class="' + (j.left.pass === false ? 'tt-late' : 'tt-ok') + '">' + word(j.left.pass) + '</span>']; })) + '</div>' + T.warn(warn) : '<p class="tt-hint">Enter a nominal value and a reading to see the error and result.</p>' };
    },
    check: function (s) { return s.no && s.item && summary(s).count ? '' : 'Before printing, add a certificate number, the instrument and at least one reading.'; },
    sheet: function (s) {
      function dl(g) { return '<table><tbody>' + FIELDS[g].map(function (f) { return '<tr><th scope="row" style="width:34%">' + esc(f[0]) + '</th><td style="white-space:pre-line">' + (f[2] === 'date' ? T.date(s[f[1]]) : esc(s[f[1]])) + '&nbsp;</td></tr>'; }).join('') + '</tbody></table>'; }
      var sum = summary(s), u = esc(s.unit);
      return { page: 'margin:10mm', html: T.doc('<div class="tt-tight"><h3>Calibration certificate</h3><p>Certificate no. <b>' + (esc(s.no) || '__________') + '</b></p><h4>1. Laboratory and customer</h4>' + dl('head').replace(/<tr>.*?<\/tr>/, '') + '<h4>2. Item calibrated</h4>' + dl('item') + '<h4>3. Method and standards</h4>' + dl('method') +
        '<h4>4. Results' + (u ? ' (' + u + ')' : '') + '</h4>' + T.table(['Nominal', 'As found', 'As left', 'Error', 'Tolerance', 'Result'], s.points.map(function (p) {
          var j = judge(s, p); return [esc(p.nominal) || '&nbsp;', esc(p.found), p.left === '' && j.left ? 'Not adjusted' : esc(p.left), j.left ? esc(j.left.text) : '', j.tol == null ? '' : '&plusmn;' + esc(String(p.tol || s.tol).replace(/^[±+\-\s]+/, '')), j.left ? word(j.left.pass) : ''];
        })) + '<p><b>Uncertainty:</b> ' + (s.U ? 'U = ' + esc(s.U) + ' ' + u + ', coverage factor k = ' + (esc(s.k) || '___') + (num(s.k) === 2 ? ' (about 95% confidence)' : '') : '____________________') + '</p><p><b>Decision rule:</b> ' + rule(s) + '</p>' + (sum.count && !sum.noLimit ? '<p><b>Overall result:</b> ' + (sum.pass ? 'Pass' : 'Fail') + '</p>' : '') +
        '<h4>5. Statements</h4><p>' + esc(s.trace) + '</p><p>These results apply only to the item identified above.</p>' + (s.remarks ? '<p><b>Remarks:</b> ' + esc(s.remarks) + '</p>' : '') +
        '<div class="keep"><h4>6. Sign-off</h4><table><tbody>' + FIELDS.sign.map(function (f) { return '<tr><th scope="row" style="width:34%">' + esc(f[0]) + '</th><td>' + esc(s[f[1]]) + '&nbsp;</td><td style="width:32%">Signature / date:<br>&nbsp;</td></tr>'; }).join('') + '</tbody></table></div></div>') };
    }
  };
})(typeof window !== 'undefined' ? window.NXT : globalThis.NXT);

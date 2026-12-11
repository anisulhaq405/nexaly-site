/* NexalyPlanner laundromat startup cost and profit calculator. Pure calculation + page binding. */
(function (root) {
  'use strict';
  var DEFAULTS = {
    washers: 20, washerPrice: 4.5, washerTurns: 4, dryers: 16, dryerPrice: 3, dryerTurns: 4, otherIncome: 0, days: 30,
    utilityPerTurn: 1.52, feePct: 0, rent: 4500, wages: 3200, repairs: 1000, insurance: 900,
    equipment: 180000, buildout: 50000, deposits: 15000, reserve: 25000, loan: 200000, rate: 10, years: 10
  };
  function payment(principal, annualRate, years) {
    if (!(principal > 0) || !(years > 0)) return 0;
    var n = Math.round(years * 12), r = annualRate / 100 / 12;
    if (r === 0) return principal / n;
    return principal * r / (1 - Math.pow(1 + r, -n));
  }
  function round2(x) { return Math.round(x * 100) / 100; }
  function calculate(i) {
    var washerTurnsMonth = i.washers * i.washerTurns * i.days;
    var washerRev = washerTurnsMonth * i.washerPrice;
    var dryerRev = i.dryers * i.dryerTurns * i.days * i.dryerPrice;
    var revenue = washerRev + dryerRev + i.otherIncome;
    var utilities = washerTurnsMonth * i.utilityPerTurn;
    var fees = revenue * i.feePct / 100;
    var fixed = i.rent + i.wages + i.repairs + i.insurance;
    var operating = revenue - utilities - fees - fixed;
    var debt = payment(i.loan, i.rate, i.years);
    var afterDebt = operating - debt;
    var startup = i.equipment + i.buildout + i.deposits + i.reserve;
    var ownerCash = Math.max(startup - i.loan, 0);
    // break-even washer turns/day, with dryer turns moving in proportion to washer turns
    var dryerPerWasherTurn = i.washerTurns > 0 && i.washers > 0 ? (i.dryers * i.dryerTurns * i.dryerPrice) / (i.washers * i.washerTurns) : 0;
    var revPerTurn = i.washerPrice + dryerPerWasherTurn;
    var contribPerTurn = revPerTurn * (1 - i.feePct / 100) - i.utilityPerTurn;
    var needed = fixed + debt - i.otherIncome * (1 - i.feePct / 100);
    var breakEven = contribPerTurn > 0 && i.washers > 0 && i.days > 0 ? needed / (contribPerTurn * i.washers * i.days) : null;
    return {
      washerRevenue: round2(washerRev), dryerRevenue: round2(dryerRev), revenue: round2(revenue),
      dryerShare: washerRev > 0 ? round2(dryerRev / washerRev * 100) : null,
      utilities: round2(utilities), fees: round2(fees), fixed: round2(fixed), operating: round2(operating),
      debtPayment: round2(debt), afterDebt: round2(afterDebt), annualAfterDebt: round2(afterDebt * 12), annualOperating: round2(operating * 12),
      startup: round2(startup), ownerCash: round2(ownerCash),
      paybackYears: afterDebt > 0 && ownerCash > 0 ? round2(ownerCash / (afterDebt * 12)) : null,
      breakEvenTurns: breakEven === null ? null : round2(breakEven),
      valueLow: round2(Math.max(operating * 12, 0) * 3), valueHigh: round2(Math.max(operating * 12, 0) * 5)
    };
  }
  var api = { DEFAULTS: DEFAULTS, calculate: calculate, payment: payment };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;
  var money = function (x) { return (x < 0 ? '−$' : '$') + Math.abs(x).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 }); };
  function read(form) {
    var out = {}, bad = [];
    Object.keys(DEFAULTS).forEach(function (k) {
      var el = form.querySelector('[name="' + k + '"]'); var v = el ? Number(el.value) : NaN;
      if (!el || el.value === '' || !isFinite(v) || v < 0) bad.push(k); out[k] = v;
    });
    return { values: out, bad: bad };
  }
  function render(form, box) {
    var r = read(form);
    if (r.bad.length) { box.innerHTML = '<p role="alert">Enter a number of 0 or more in every field.</p>'; return; }
    var i = r.values, o = calculate(i), notes = [];
    if (i.washerTurns > 8) notes.push('Washer turns above 8 a day are above the range the Coin Laundry Association reports (about 3 to 8+). Check the evidence.');
    if (i.washerTurns < 3) notes.push('Fewer than 3 turns a day is at the low end of the Coin Laundry Association range.');
    if (o.dryerShare !== null && (o.dryerShare < 40 || o.dryerShare > 60)) notes.push('Dryer income is ' + o.dryerShare + '% of washer income; the Coin Laundry Association says it is usually 40–60%.');
    var row = function (a, b, strong) { return '<tr><td>' + a + '</td><td>' + (strong ? '<strong>' + b + '</strong>' : b) + '</td></tr>'; };
    box.innerHTML = '<div class="table-wrap"><table><caption>Monthly result</caption><tbody>' +
      row('Washer revenue', money(o.washerRevenue)) + row('Dryer revenue (' + (o.dryerShare === null ? '–' : o.dryerShare + '% of washer') + ')', money(o.dryerRevenue)) +
      row('Total revenue', money(o.revenue), true) + row('Utilities', '−' + money(o.utilities)) + row('Card and payment fees', '−' + money(o.fees)) +
      row('Rent, wages, repairs, insurance', '−' + money(o.fixed)) + row('Operating cash before loan', money(o.operating), true) +
      row('Loan payment (principal + interest)', '−' + money(o.debtPayment)) + row('Cash left after loan', money(o.afterDebt), true) + '</tbody></table></div>' +
      '<div class="table-wrap"><table><caption>Startup and return</caption><tbody>' +
      row('Total startup cost', money(o.startup)) + row('Owner cash needed (startup − loan)', money(o.ownerCash)) +
      row('Cash left after loan, per year', money(o.annualAfterDebt), true) +
      row('Years to recover owner cash', o.paybackYears === null ? 'Not recovered at these inputs' : o.paybackYears + ' years') +
      row('Break-even washer turns per day', o.breakEvenTurns === null ? 'Not reachable at these prices and costs' : o.breakEvenTurns) +
      row('Indicative value at 3–5× yearly operating cash', money(o.valueLow) + ' – ' + money(o.valueHigh)) + '</tbody></table></div>' +
      (notes.length ? '<ul>' + notes.map(function (n) { return '<li>' + n + '</li>'; }).join('') + '</ul>' : '');
  }
  document.addEventListener('DOMContentLoaded', function () {
    var form = document.getElementById('lc-form'), box = document.getElementById('lc-result');
    if (!form || !box) return;
    form.addEventListener('input', function () { render(form, box); });
    var reset = document.getElementById('lc-reset');
    if (reset) reset.addEventListener('click', function () {
      Object.keys(DEFAULTS).forEach(function (k) { var el = form.querySelector('[name="' + k + '"]'); if (el) el.value = DEFAULTS[k]; });
      render(form, box);
    });
    render(form, box);
  });
})(this);

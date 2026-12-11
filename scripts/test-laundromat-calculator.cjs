// Checks the laundromat calculator against the worked example shown on /tools/laundromat-profit-calculator/.
const assert = require('assert');
const { DEFAULTS, calculate, payment } = require('../assets/js/laundromat-calculator-20261211.js');
const o = calculate(DEFAULTS);
const expect = { washerRevenue: 10800, dryerRevenue: 5760, revenue: 16560, dryerShare: 53.33, utilities: 3648, fixed: 9600,
  operating: 3312, debtPayment: 2643.01, afterDebt: 668.99, startup: 270000, ownerCash: 70000, paybackYears: 8.72,
  breakEvenTurns: 3.79, valueLow: 119232, valueHigh: 198720 };
for (const [k, v] of Object.entries(expect)) assert.strictEqual(o[k], v, k);
const t3 = calculate(Object.assign({}, DEFAULTS, { washerTurns: 3, dryerTurns: 3 }));
assert.strictEqual(t3.operating, 84); assert.strictEqual(t3.paybackYears, null);
const t5 = calculate(Object.assign({}, DEFAULTS, { washerTurns: 5, dryerTurns: 5 }));
assert.strictEqual(t5.afterDebt, 3896.99); assert.strictEqual(t5.paybackYears, 1.5);
assert.strictEqual(Math.round(payment(1200, 0, 1)), 100);
assert.strictEqual(payment(0, 10, 10), 0);
console.log('PASS laundromat calculator');

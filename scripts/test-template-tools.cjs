/* Checks the results, backups and escaping of the fill-in tools on template pages. */
const assert = require('assert');
const { PAGES, T } = require('./build-template-tools.cjs');
const tools = T.tools, day = '2026-12-23';
T.today = () => day;

// Every tool: example and defaults render, survive a backup round trip, and never output typed HTML.
const evil = '"><img src=x onerror=alert(1)>';
const poison = v => typeof v === 'string' ? evil : Array.isArray(v) ? v.map(poison) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, poison(x)])) : v;
for (const id of Object.keys(PAGES)) {
  const tool = tools[id], all = s => T.form(tool, s) + tool.sheet(s).html;
  for (const s of [tool.defaults(), tool.example()]) {
    assert(!/undefined|NaN|\[object/.test(all(s)), id + ' prints a broken value');
    const back = T.conform(tool.shape(), JSON.parse(JSON.stringify(s))); if (tool.repair) tool.repair(back);
    assert.deepStrictEqual(back, s, id + ' backup round trip');
  }
  for (const bad of [{}, [], null, 5, { items: 'x', weeks: { __proto__: 1 }, funds: [null] }, poison(tool.example())]) {
    const s = T.conform(tool.shape(), bad); if (tool.repair) tool.repair(s);
    assert(!/<img src=x/i.test(all(s)), id + ' must escape typed text');
  }
}

// Price tags
let p = tools['price-tag-template'], s = p.example();
assert.equal(p.tags(s).length, 10);
assert.deepStrictEqual(p.steps(s, { price: '48', date: '2027-01-01' }).map(x => [x.price, x.from]), [[36, '2027-01-31'], [24, '2027-03-02']]);
s.items[0].qty = '11'; assert.equal((p.sheet(s).html.match(/tt-page/g) || []).length, 2);
s.type = 'label'; s.skip = '25'; assert.equal((p.sheet(s).html.match(/tt-page/g) || []).length, 2);

// Calibration: same figures as the worked example on the page
p = tools['calibration-certificate-template']; s = p.example();
assert.deepStrictEqual({ ...p.summary(s) }, { count: 5, noLimit: false, fail: 0, foundFail: 2, pass: true });
assert.equal(p.judge(s, s.points[3]).found.text, '+0.04');
assert.equal(p.judge(s, { nominal: '10', found: '10.03', left: '', tol: '' }).left.pass, true, 'exactly on the limit passes');
s.rule = 'guard'; assert.equal(p.summary(s).fail, 2);

// Gradebook: same student as the page example
p = tools['teacher-planner-printable']; s = p.defaults(); s.work = [{ max: '10' }, { max: '20' }, { max: '50' }];
let g = p.grade(s, { scores: ['9', '18', '44'] }); assert.equal(g.pct, 88.75); assert.equal(g.letter, 'B');
g = p.grade(s, { scores: ['9', '18', ''] }); assert.equal(Math.round(g.pct), 90); assert.equal(g.letter, 'A');
p.openWeek(s, '2027-01-13'); assert.equal(s.week, '2027-01-11');

// Savings challenge
p = tools['52-week-savings-challenge-printable'];
const total = (type, x) => p.status(Object.assign(p.defaults(), { type }, x), day).total;
assert.equal(total('classic'), 1378); assert.equal(total('reverse'), 1378); assert.equal(total('step'), 6890); assert.equal(total('fixed'), 1040); assert.equal(total('goal', { goal: '999.99' }), 999.99);
s = p.defaults(); s.done[0] = true; let st = p.status(s, '2027-01-22');
assert.deepStrictEqual([st.now, st.behind, st.due, st.saved], [4, 2, 5, 1]);

// Car log
p = tools['car-maintenance-log-printable']; s = p.defaults(); s.odo = '14900'; s.log = [{ date: '2026-09-01', mi: '10000', service: 'oil and filter change', cost: '60', shop: '' }];
let d = p.due(s, s.plan[0], day); assert.deepStrictEqual([d.mi, d.date, d.state], [15000, '2027-03-01', 'soon']);
s.odo = '15001'; assert.equal(p.due(s, s.plan[0], day).state, 'late');

// Sinking funds: the page formula, $720 in 7 months
p = tools['sinking-funds-tracker']; s = p.defaults(); const f = { id: 'f1', name: 'Car', goal: '720', due: '2027-07-23', start: '' };
assert.equal(p.calc(s, f, day).per, 102.86);
s.log = [{ fund: 'f1', kind: 'in', amount: '200' }, { fund: 'f1', kind: 'out', amount: '80' }]; assert.equal(p.calc(s, f, day).per, 85.71);
f.due = '2026-12-01'; assert.equal(p.calc(s, f, day).state, 'past');

// Calendar
p = tools['yearly-calendar-2027']; const h = p.holidays(2027);
['2027-01-18', '2027-02-15', '2027-05-31', '2027-09-06', '2027-10-11', '2027-11-25'].forEach(x => assert(h[x], x)); assert.equal(Object.keys(h).length, 11);
const e = { date: '2027-01-31', end: '', text: 'Rent', repeat: 'month' };
assert(p.hits(e, '2027-02-28') && p.hits(e, '2027-03-31') && !p.hits(e, '2027-03-30') && !p.hits(e, '2026-12-31'));
assert(p.hits({ ...e, repeat: 'two' }, '2027-02-14') && !p.hits({ ...e, repeat: 'two' }, '2027-02-07'));
assert(p.hits({ ...e, repeat: 'no', end: '2027-02-02' }, '2027-02-02'));

// Budget proposal
p = tools['budget-proposal-template']; const c = p.calc(p.example()); assert.deepStrictEqual([c.sub, c.cont, c.total], [14850, 1485, 16335]);

// Wheel of life: the page example
p = tools['wheel-of-life-worksheet']; let r = p.result(p.example());
assert.deepStrictEqual([r.average, r.lowScore, r.low.map(a => a.name), r.change], [6, 4, ['Rest'], 1]);

// Project timeline: the page schedule, then the delay described under it
p = tools['project-timeline-template']; s = p.example(); let t = p.plan(s);
assert.deepStrictEqual(t.rows.map(x => [x.start, x.finish, x.slack]), [['2026-12-07', '2026-12-08', 0], ['2026-12-09', '2026-12-11', 0], ['2026-12-09', '2026-12-10', 1], ['2026-12-14', '2026-12-14', 0]]);
s.tasks[1].days = '5'; assert.equal(p.plan(s).finish, '2026-12-16');
s.tasks[0].after = 'D'; assert(/circle/.test(p.plan(s).errors[0]));
s = p.example(); s.tasks[1].after = 'Z'; assert(/no task has that ID/.test(p.plan(s).errors[0]));
s = p.example(); s.tasks[3].from = '2026-12-19'; assert.equal(p.plan(s).finish, '2026-12-21', 'a weekend date moves to Monday');
s.week = '7'; assert.equal(p.plan(s).finish, '2026-12-19');

// Purchase order: the $78 example, then discount before tax
p = tools['purchase-order-template']; s = p.example(); assert.equal(p.totals(s).total, 78);
s.discount = '10'; s.tax = '10'; assert.deepStrictEqual({ ...p.totals(s) }, { sub: 70, discount: 10, tax: 6, shipping: 8, total: 74 });
s.discount = ''; s.lines[0].price = ''; assert.equal(p.problems(s).length, 1);

// Packing slip: 12 of 20 leaves 8, and the next slip starts with those 8
p = tools['packing-slip-template']; s = p.example(); assert.deepStrictEqual(s.lines.map(p.open), [8, 0]);
global.confirm = () => true; p.actions.next(s, '', { say() {} });
assert.deepStrictEqual(s.lines.map(l => [l.item, l.prior, l.now, p.open(l)]), [['Replacement filter', '12', '8', 0]]);
assert.equal(p.open({ ordered: '20', prior: '12', cancelled: '3', now: '6' }), null);

// Pasted cells and CSV
assert.deepStrictEqual(T.parseCells('a,"b, ""c""",3\r\n\r\nd,e,f'), [['a', 'b, "c"', '3'], ['d', 'e', 'f']]);
assert.equal(T.csv([['=1+1', '-5', 'a,b']]), '\ufeff\'=1+1,-5,"a,b"\r\n');
console.log('Template tools: all checks passed.');

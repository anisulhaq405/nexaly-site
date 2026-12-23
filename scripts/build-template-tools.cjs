/* Puts the first render of each fill-in tool into its template page, between the template-tool markers,
   so the form is in the HTML before any script runs. Run after editing assets/js/template-tools/ or
   assets/css/template-tools.css, then run seo-build.py. Use --check to verify without writing. */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const root = path.resolve(__dirname, '..'), dir = path.join(root, 'assets/js/template-tools');
const PAGES = {
  'price-tag-template': 'price-tag-template', 'calibration-certificate-template': 'calibration-certificate-template',
  'dopamine-menu-template': 'dopamine-menu-template', 'printable-planner-covers-2027': 'printable-planner-covers-2027',
  'teacher-planner-printable': 'teacher-planner-printable', '52-week-savings-challenge-printable': '52-week-savings-challenge-printable',
  'car-maintenance-log-printable': 'car-maintenance-log-printable', 'sinking-funds-tracker': 'sinking-funds-tracker',
  'yearly-calendar-2027': 'calendar', 'three-month-calendar-2027': 'calendar',
  'budget-proposal-template': 'budget-proposal-template', 'wheel-of-life-worksheet': 'wheel-of-life-worksheet',
  'project-timeline-template': 'project-timeline-template', 'purchase-order-template': 'purchase-order-template',
  'packing-slip-template': 'packing-slip-template'
};
// Structured data name of each tool. Only pages with a working tool are marked up as web applications.
const APPS = {
  'price-tag-template': 'Price Tag Maker', 'calibration-certificate-template': 'Calibration Certificate Maker', 'dopamine-menu-template': 'Dopamine Menu Builder',
  'printable-planner-covers-2027': '2027 Planner Cover Maker', 'teacher-planner-printable': 'Teacher Planner', '52-week-savings-challenge-printable': '52-Week Savings Challenge Tracker',
  'car-maintenance-log-printable': 'Car Maintenance Log', 'sinking-funds-tracker': 'Sinking Funds Tracker', 'yearly-calendar-2027': '2027 Yearly Calendar Maker',
  'three-month-calendar-2027': '2, 3 and 6 Month Calendar Maker', 'budget-proposal-template': 'Budget Proposal Maker', 'wheel-of-life-worksheet': 'Wheel of Life Tool',
  'project-timeline-template': 'Project Timeline Builder', 'purchase-order-template': 'Purchase Order Maker', 'packing-slip-template': 'Packing Slip Maker'
};
const PERSONAL = ['dopamine-menu-template', 'printable-planner-covers-2027', 'teacher-planner-printable', '52-week-savings-challenge-printable', 'car-maintenance-log-printable', 'sinking-funds-tracker', 'yearly-calendar-2027', 'three-month-calendar-2027', 'wheel-of-life-worksheet'];
const T = require(path.join(dir, 'core.js'));
new Set(Object.values(PAGES)).forEach(f => require(path.join(dir, f + '.js')));
// "Due" results depend on the day the page is opened, so the build uses a fixed day and mount() redraws them.
T.today = () => '2027-01-01';
const rev = file => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, file))).digest('hex').slice(0, 12);
const link = file => '/' + file + '?v=' + rev(file);

function schema(id) {
  const url = 'https://nexalyplanner.com/tools/' + id + '/';
  return '<script type="application/ld+json">' + JSON.stringify({
    '@context': 'https://schema.org', '@type': 'WebApplication', '@id': url + '#app', name: APPS[id], url: url, description: T.tools[id].lead,
    applicationCategory: PERSONAL.includes(id) ? 'ProductivityApplication' : 'BusinessApplication', operatingSystem: 'Web browser', isAccessibleForFree: true,
    offers: { '@type': 'Offer', price: '0', priceCurrency: 'USD' }
  }) + '</script>';
}
function render(id) {
  return '<!-- template-tool:start --><link rel="stylesheet" href="' + link('assets/css/template-tools.css') + '">' + T.section(id) + schema(id) +
    '<script src="' + link('assets/js/template-tools/core.js') + '" defer></script><script src="' + link('assets/js/template-tools/' + PAGES[id] + '.js') + '" defer></script><!-- template-tool:end -->';
}
if (require.main === module) {
  let stale = 0;
  for (const id of Object.keys(PAGES)) {
    const file = path.join(root, 'tools', id, 'index.html'), html = fs.readFileSync(file, 'utf8');
    const mark = /<!-- template-tool:start -->[\s\S]*?<!-- template-tool:end -->/;
    if (!mark.test(html)) throw new Error(id + ' has no template-tool markers');
    const next = html.replace(mark, () => render(id));
    if (next === html) continue;
    if (process.argv.includes('--check')) { console.error(id + ' is out of date'); stale++; } else { fs.writeFileSync(file, next); console.log('updated', id); }
  }
  if (stale) { console.error('Run: node scripts/build-template-tools.cjs'); process.exit(1); }
}
module.exports = { PAGES, T };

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
  'budget-proposal-template': 'budget-proposal-template', 'user-manual-template': 'user-manual-template'
};
const T = require(path.join(dir, 'core.js'));
new Set(Object.values(PAGES)).forEach(f => require(path.join(dir, f + '.js')));
// "Due" results depend on the day the page is opened, so the build uses a fixed day and mount() redraws them.
T.today = () => '2027-01-01';
const rev = file => crypto.createHash('sha256').update(fs.readFileSync(path.join(root, file))).digest('hex').slice(0, 12);
const link = file => '/' + file + '?v=' + rev(file);

function render(id) {
  return '<!-- template-tool:start --><link rel="stylesheet" href="' + link('assets/css/template-tools.css') + '">' + T.section(id) +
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

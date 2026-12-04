'use strict';

function billTotals(rows, today) {
  const nextWeek = new Date(today + 'T00:00:00Z');
  nextWeek.setUTCDate(nextWeek.getUTCDate() + 6);
  const last = nextWeek.toISOString().slice(0, 10);
  return rows.reduce((totals, row) => {
    if (row.paid) return totals;
    totals.unpaid += row.amount;
    if (row.due < today) totals.overdue += row.amount;
    else if (row.due <= last) totals.upcoming += row.amount;
    return totals;
  }, { overdue: 0, upcoming: 0, unpaid: 0 });
}

function weeklyCapacity(available, buffer, rows) {
  const usable = available - buffer;
  const demand = rows.reduce((sum, row) => sum + row.minutes, 0);
  return { usable, demand, spare: Math.max(0, usable - demand), over: Math.max(0, demand - usable) };
}

function billActions(rows, today) {
  return rows.filter(row => !row.paid).map(row => {
    const start = new Date(row.due + 'T00:00:00Z');
    start.setUTCDate(start.getUTCDate() - row.lead);
    const startDate = start.toISOString().slice(0, 10);
    return { ...row, startDate, ready: startDate <= today };
  }).sort((a, b) => a.startDate.localeCompare(b.startDate) || a.due.localeCompare(b.due));
}

function resetPlan(rows, usable, block) {
  const anchor = rows[0];
  return {
    needsBlock: rows.filter(row => row.minutes > block),
    fallbackFits: anchor.minimum <= Math.min(usable, block),
    remaining: Math.max(0, usable - anchor.minimum)
  };
}

if (typeof module === 'object') module.exports = { billTotals, weeklyCapacity, billActions, resetPlan };

if (typeof document !== 'undefined') {
  const form = document.querySelector('#adhd-workflow');
  if (form) setupWorkflow(form);
}

function setupWorkflow(form) {
  const bills = form.dataset.workflow === 'bills';
  const rows = form.querySelector('#workflow-rows');
  const result = document.querySelector('#workflow-result');
  const error = document.querySelector('#workflow-error');
  const currency = form.querySelector('#currency');
  const template = document.querySelector('#workflow-row');
  const date = form.querySelector('#as-of');
  const available = form.querySelector('#available');
  const buffer = form.querySelector('#buffer');
  const addButton = form.querySelector('#add-row');
  const rowLimit = bills ? 40 : 3;
  let nextRowId = 0;

  function addRow(values = {}) {
    if (rows.children.length >= rowLimit) return;
    const row = template.content.firstElementChild.cloneNode(true);
    nextRowId += 1;
    row.querySelectorAll('label').forEach(label => {
      const field = label.querySelector('input');
      field.id = 'row-' + nextRowId + '-' + field.name;
      label.htmlFor = field.id;
      if (field.type === 'checkbox') field.checked = values[field.name] ?? field.checked;
      else field.value = values[field.name] ?? field.value;
    });
    row.querySelector('button').addEventListener('click', () => {
      row.remove();
      addButton.disabled = false;
      addButton.focus();
      revise();
    });
    rows.append(row);
    addButton.disabled = rows.children.length >= rowLimit;
  }

  function revise() {
    result.replaceChildren();
    error.textContent = '';
  }

  function showResults(items) {
    const list = document.createElement('dl');
    for (const [label, amount] of items) {
      const term = document.createElement('dt');
      const value = document.createElement('dd');
      term.textContent = label;
      value.textContent = amount;
      list.append(term, value);
    }
    result.replaceChildren(list);
  }

  function addSummary(heading, description, entries = []) {
    const title = document.createElement('h3');
    title.textContent = heading;
    result.append(title);
    if (description) {
      const paragraph = document.createElement('p');
      paragraph.textContent = description;
      result.append(paragraph);
    }
    if (!entries.length) return;
    const list = document.createElement('ol');
    for (const entry of entries) {
      const item = document.createElement('li');
      item.textContent = entry;
      list.append(item);
    }
    result.append(list);
  }

  function nextBillAction(row) {
    if (row.pending) return 'Verify that the scheduled payment posted before marking it paid.';
    return row.action.trim() || 'Open the statement and confirm the amount and due date.';
  }

  function calculate() {
    error.textContent = '';
    const inputs = [...rows.children].map(row => Object.fromEntries(
      [...row.querySelectorAll('input')].map(input => [input.name, input.type === 'checkbox' ? input.checked : input.value])
    ));
    if (!inputs.length) {
      error.textContent = 'Add at least one row to calculate.';
      return;
    }
    if (bills) {
      const totals = billTotals(inputs.map(row => ({
        ...row, amount: Math.round(Number(row.amount) * 100)
      })), date.value);
      const format = new Intl.NumberFormat(undefined, { style: 'currency', currency: currency.value });
      showResults([['Overdue unpaid', format.format(totals.overdue / 100)], ['Due today through the next six days', format.format(totals.upcoming / 100)], ['Total unpaid', format.format(totals.unpaid / 100)]]);
      const queue = billActions(inputs.map(row => ({ ...row, lead: Number(row.lead) })), date.value);
      const next = queue.find(row => row.ready);
      addSummary('Start here', next
        ? next.label + ' — ' + nextBillAction(next)
        : queue.length ? 'Next review: ' + queue[0].startDate + ' for ' + queue[0].label : 'All entered bills are marked paid.');
      addSummary('Action queue', null, queue.map(row =>
        row.label + ' — ' + (row.due < date.value ? 'Overdue' : row.ready ? 'Ready to review' : 'Later') +
        ' · start ' + row.startDate + ' · due ' + row.due + ' · ' + nextBillAction(row)));
    } else {
      if (Number(buffer.value) > Number(available.value)) {
        error.textContent = 'Buffer must fit within available time.';
        return;
      }
      const totals = weeklyCapacity(Number(available.value), Number(buffer.value), inputs.map(row => ({
        ...row, minutes: Number(row.minutes)
      })));
      showResults([['Usable time after buffer', totals.usable + ' min'], ['Planned priority time', totals.demand + ' min'], ['Spare time', totals.spare + ' min'], ['Time over capacity', totals.over + ' min']]);
      const block = Number(form.elements.longest.value);
      const priorities = inputs.map(row => ({ ...row, minutes: Number(row.minutes), minimum: Number(row.minimum) }));
      if (block > Number(available.value) || priorities.some(row => row.minimum > row.minutes)) {
        revise();
        error.textContent = 'The longest block must fit within free time, and each restart step must fit within its priority estimate.';
        return;
      }
      const plan = resetPlan(priorities, totals.usable, block);
      const anchor = priorities[0];
      addSummary('Start here', anchor.label + ' — ' + anchor.action + ' (' + anchor.minimum + ' min).');
      addSummary('If the week goes off plan', plan.fallbackFits
        ? 'Do only that restart step. It leaves ' + plan.remaining + ' usable minutes unassigned. Revisit the other priorities at your next reset.'
        : 'The restart step needs more time than your available block or usable weekly time. Shorten the step or find a new block before committing.');
      addSummary('Check for fragmented time', plan.needsBlock.length
        ? 'These estimates exceed your longest block. Split them into sessions if the work allows: ' +
          plan.needsBlock.map(row => row.label).join(', ') + '.'
        : 'Each estimate fits within the longest block on its own. Assign actual times to verify the whole plan.');

    }
  }

  form.addEventListener('submit', event => { event.preventDefault(); calculate(); });
  form.addEventListener('input', revise);
  addButton.addEventListener('click', () => {
    addRow();
    rows.lastElementChild.querySelector('input').focus();
    revise();
  });
  document.querySelector('#workflow-example').addEventListener('click', () => {
    if (inputsHaveEntries() && !window.confirm('Replace the current rows with the example?')) return;
    rows.replaceChildren();
    if (bills) {
      date.value = '2026-12-04';
      currency.value = 'USD';
      addRow({ label: 'Internet', due: '2026-12-03', amount: '50', action: 'Open the provider portal and check the balance', lead: '2' });
      addRow({ label: 'Electricity', due: '2026-12-09', amount: '80', pending: true, lead: '5' });
      addRow({ label: 'Water', due: '2026-12-11', amount: '25', action: 'Find the water statement', lead: '2' });
      addRow({ label: 'Phone', due: '2026-12-05', amount: '35', paid: true, action: 'File receipt' });
    } else {
      available.value = '180';
      buffer.value = '30';
      form.elements.longest.value = '60';
      addRow({ label: 'Submit course essay', action: 'Open the draft and write three headings', minutes: '75', minimum: '10' });
      addRow({ label: 'Review invoices', action: 'Find the first invoice', minutes: '45', minimum: '5' });
      addRow({ label: 'Prepare next week', action: 'Open the calendar and add the first appointment', minutes: '45', minimum: '5' });
    }
    calculate();
  });
  function inputsHaveEntries() {
    return [...rows.querySelectorAll('input')].some(input => input.type === 'checkbox' ? input.checked : input.value !== input.defaultValue);
  }
  document.querySelector('#workflow-print').addEventListener('click', () => window.print());
  if (date) {
    const now = new Date();
    date.value = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  }
  addRow();
}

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

if (typeof module === 'object') module.exports = { billTotals, weeklyCapacity };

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
    } else {
      if (Number(buffer.value) > Number(available.value)) {
        error.textContent = 'Buffer must fit within available time.';
        return;
      }
      const totals = weeklyCapacity(Number(available.value), Number(buffer.value), inputs.map(row => ({
        ...row, minutes: Number(row.minutes)
      })));
      showResults([['Usable time after buffer', totals.usable + ' min'], ['Planned priority time', totals.demand + ' min'], ['Spare time', totals.spare + ' min'], ['Time over capacity', totals.over + ' min']]);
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
      addRow({ label: 'Internet', due: '2026-12-03', amount: '50', action: 'Check invoice' });
      addRow({ label: 'Electricity', due: '2026-12-09', amount: '80', action: 'Confirm statement' });
      addRow({ label: 'Water', due: '2026-12-11', amount: '25', action: 'Review next week' });
      addRow({ label: 'Phone', due: '2026-12-05', amount: '35', paid: true, action: 'File receipt' });
    } else {
      available.value = '180';
      buffer.value = '30';
      addRow({ label: 'Submit course essay', action: 'Open the outline', minutes: '75' });
      addRow({ label: 'Review invoices', action: 'Find the statement', minutes: '45' });
      addRow({ label: 'Prepare next week', action: 'List fixed appointments', minutes: '45' });
    }
    calculate();
  });
  function inputsHaveEntries() {
    return [...rows.querySelectorAll('input')].some(input => input.type === 'checkbox' ? input.checked : Boolean(input.value));
  }
  document.querySelector('#workflow-print').addEventListener('click', () => window.print());
  if (date) {
    const now = new Date();
    date.value = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  }
  addRow();
}

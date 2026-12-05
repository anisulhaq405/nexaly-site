'use strict';

const form = document.querySelector('#goal-plan');
const body = document.querySelector('#goal-weeks');
const output = document.querySelector('#goal-result');
const storageKey = 'nexaly-twelve-week-plan-v1';

for (let week = 1; week <= 12; week += 1) {
  const row = body.insertRow();
  const heading = document.createElement('th');
  heading.scope = 'row';
  heading.textContent = week;
  row.append(heading);
  for (const [label, type] of [['Planned actions', 'number'], ['Completed actions', 'number'], ['Next adjustment', 'text']]) {
    const input = document.createElement('input');
    input.type = type;
    input.setAttribute('aria-label', label + ' for week ' + week);
    if (type === 'number') {
      input.min = '0';
      input.max = '10000';
      input.step = '1';
    } else {
      input.maxLength = 140;
    }
    row.insertCell().append(input);
  }
}

const inputs = [...form.querySelectorAll('input')];

function score() {
  let planned = 0;
  let completed = 0;
  let scored = 0;
  for (const row of body.rows) {
    const [target, actual] = row.querySelectorAll('input');
    if (target.value === '' || actual.value === '') continue;
    planned += Number(target.value);
    completed += Number(actual.value);
    scored += 1;
  }
  output.textContent = planned > 0
    ? completed + ' of ' + planned + ' actions completed across ' + scored + ' scored weeks (' + (completed / planned * 100).toFixed(1) + '%).'
    : 'No completion rate yet. Enter a positive planned total and record actuals for the weeks you are reviewing.';
}

function apply(values) {
  inputs.forEach((input, index) => { input.value = values[index] ?? ''; });
  if (form.checkValidity()) score();
}

form.addEventListener('submit', event => {
  event.preventDefault();
  score();
});
form.addEventListener('input', () => { output.textContent = ''; });

document.querySelector('#goal-sample').addEventListener('click', () => {
  if (inputs.some(input => input.value) && !confirm('Replace current entries with the example?')) return;
  apply(['Complete 12 customer interviews', '', '5', '4', 'Send invitations one day earlier', '3', '3', 'Keep the shorter script']);
});

const saveStatus = document.querySelector('#goal-save-status');
document.querySelector('#goal-save').addEventListener('click', () => {
  if (!form.reportValidity()) return;
  try {
    localStorage.setItem(storageKey, JSON.stringify(inputs.map(input => input.value)));
    saveStatus.textContent = 'Plan saved in this browser.';
  } catch {
    saveStatus.textContent = 'This browser blocked saving. You can print or save a PDF.';
  }
});

try {
  const saved = JSON.parse(localStorage.getItem(storageKey));
  if (Array.isArray(saved)) apply(saved);
} catch {
  saveStatus.textContent = 'Browser storage is unavailable or the saved plan could not be read.';
}

document.querySelector('#goal-print').addEventListener('click', () => window.print());

'use strict';

function quadrant(urgent, important) {
  if (important) return urgent ? 'Do first' : 'Schedule';
  return urgent ? 'Delegate or simplify' : 'Drop or defer';
}

if (typeof module === 'object') module.exports = quadrant;

if (typeof document !== 'undefined') {
  const form = document.getElementById('priority-form');
  const output = document.getElementById('priority-result');
  const list = document.getElementById('priority-list');
  form.addEventListener('submit', event => {
    event.preventDefault();
    const fields = form.elements;
    const task = fields.task.value.trim();
    if (!task) {
      output.textContent = 'Enter a specific task.';
      fields.task.focus();
      return;
    }
    const bucket = quadrant(fields.urgent.checked, fields.important.checked);
    const action = fields.action.value.trim();
    const row = document.createElement('li');
    row.textContent = task + ' — ' + bucket + (action ? ' · ' + action : '');
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.textContent = 'Remove';
    remove.setAttribute('aria-label', 'Remove ' + task);
    remove.addEventListener('click', () => {
      row.remove();
      fields.task.focus();
    });
    row.append(' ', remove);
    list.append(row);
    output.textContent = 'Added to ' + bucket + '.';
    form.reset();
    fields.task.focus();
  });
  document.getElementById('priority-print').addEventListener('click', () => window.print());
}

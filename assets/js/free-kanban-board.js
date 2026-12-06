'use strict';

const columns = ['Ready', 'Doing', 'Done'];
const board = document.getElementById('kanban-board');
const form = document.getElementById('kanban-form');
const status = document.getElementById('kanban-status');
const storageKey = 'nexaly-free-kanban-v1';
let tasks = [];

try {
  const value = JSON.parse(localStorage.getItem(storageKey) || '[]');
  if (Array.isArray(value)) {
    tasks = value.filter(task => task && typeof task.title === 'string' &&
      typeof task.next === 'string' && columns.includes(task.column));
  }
} catch {
  status.textContent = 'Saved cards could not be loaded in this browser.';
}

function save(message) {
  try {
    localStorage.setItem(storageKey, JSON.stringify(tasks));
    status.textContent = message;
  } catch {
    status.textContent = message + ' Browser storage is unavailable. Export to keep a copy.';
  }
}

function button(label, action) {
  const control = document.createElement('button');
  control.type = 'button';
  control.textContent = label;
  control.addEventListener('click', action);
  return control;
}

function render() {
  board.replaceChildren();
  for (const column of columns) {
    const section = document.createElement('section');
    const heading = document.createElement('h3');
    const selected = tasks.filter(task => task.column === column);
    heading.textContent = column + ' (' + selected.length + (column === 'Doing' ? '/2' : '') + ')';
    section.append(heading);
    if (!selected.length) {
      const empty = document.createElement('p');
      empty.textContent = 'No cards';
      section.append(empty);
    }
    for (const task of selected) {
      const card = document.createElement('article');
      const title = document.createElement('strong');
      title.textContent = task.title;
      card.append(title);
      if (task.next) {
        const next = document.createElement('p');
        next.textContent = task.next;
        card.append(next);
      }
      const move = document.createElement('select');
      move.setAttribute('aria-label', 'Move ' + task.title);
      for (const option of columns) move.add(new Option(option, option, false, option === column));
      move.addEventListener('change', () => {
        const destination = move.value;
        if (destination === 'Doing' && tasks.filter(t => t.column === 'Doing').length >= 2) {
          move.value = column;
          status.textContent = 'Doing is full. Finish or move a card before starting another.';
          return;
        }
        task.column = destination;
        save('Moved ' + task.title + ' to ' + destination + '.');
        render();
        form.elements.title.focus();
      });
      const remove = button('Remove', () => {
        tasks = tasks.filter(item => item !== task);
        save('Removed ' + task.title + '.');
        render();
        form.elements.title.focus();
      });
      remove.setAttribute('aria-label', 'Remove ' + task.title);
      card.append(move, remove);
      section.append(card);
    }
    board.append(section);
  }
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const title = form.elements.title.value.trim();
  if (!title) {
    status.textContent = 'Enter a task title.';
    form.elements.title.focus();
    return;
  }
  tasks.push({ title, next: form.elements.next.value.trim(), column: 'Ready' });
  save('Added ' + title + ' to Ready.');
  render();
  form.reset();
  form.elements.title.focus();
});

document.getElementById('kanban-export').addEventListener('click', () => {
  const url = URL.createObjectURL(new Blob([JSON.stringify(tasks, null, 2)], { type: 'application/json' }));
  const download = document.createElement('a');
  download.href = url;
  download.download = 'kanban-board.json';
  download.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

document.getElementById('kanban-print').addEventListener('click', () => window.print());
render();

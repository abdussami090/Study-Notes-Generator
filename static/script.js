const input = document.querySelector('#study-text');
const fileInput = document.querySelector('#file-input');
const errorBox = document.querySelector('#error');
const generateButton = document.querySelector('#generate');
const results = document.querySelector('#results');
let notes = null;

function showError(message) { errorBox.textContent = message; errorBox.hidden = !message; }
function updateCount() { const count = (input.value.match(/[A-Za-z]+(?:['’-][A-Za-z]+)*/g) || []).length; document.querySelector('#word-count').textContent = `${count} words · 50 words minimum`; }
input.addEventListener('input', updateCount);
fileInput.addEventListener('change', async () => {
  const file = fileInput.files[0];
  if (!file) return;
  if (!file.name.toLowerCase().endsWith('.txt')) { showError('Please choose a .txt file.'); fileInput.value = ''; return; }
  if (file.size > 1024 * 1024) { showError('Please choose a file smaller than 1 MB.'); fileInput.value = ''; return; }
  try { input.value = await file.text(); updateCount(); showError(''); }
  catch { showError('Could not read that file. Please try again.'); }
  fileInput.value = '';
});
function make(tag, text, className) { const el = document.createElement(tag); el.textContent = text; if (className) el.className = className; return el; }
function render(data) {
  document.querySelector('#summary').textContent = data.summary;
  const points = document.querySelector('#key-points'); points.replaceChildren(...data.key_points.map(point => make('li', point)));
  const keywords = document.querySelector('#keywords'); keywords.replaceChildren(...data.keywords.map(word => make('span', word, 'keyword')));
  const questions = document.querySelector('#questions'); questions.replaceChildren(...data.questions.map(item => {
    const li = make('li', item.question); const details = document.createElement('details');
    details.append(make('summary', 'Reveal answer'), make('span', item.answer)); li.append(details); return li;
  }));
  results.hidden = false;
}
generateButton.addEventListener('click', async () => {
  showError(''); generateButton.disabled = true; generateButton.querySelector('.button-label').hidden = true; generateButton.querySelector('.spinner').hidden = false;
  try {
    const response = await fetch('/generate', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text: input.value})});
    const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
    notes = data; render(data); results.scrollIntoView({behavior: 'smooth', block: 'start'});
  } catch (error) { showError(error.message || 'Could not connect to the server. Please try again.'); }
  finally { generateButton.disabled = false; generateButton.querySelector('.button-label').hidden = false; generateButton.querySelector('.spinner').hidden = true; }
});
function notesText() { return `STUDY NOTES\n\nSUMMARY\n${notes.summary}\n\nKEY POINTS\n${notes.key_points.map(p => `- ${p}`).join('\n')}\n\nKEYWORDS\n${notes.keywords.join(', ')}\n\nQUIZ\n${notes.questions.map((q, i) => `${i + 1}. ${q.question}\n   Answer: ${q.answer}`).join('\n\n')}\n`; }
document.querySelector('#copy').addEventListener('click', async event => {
  try { await navigator.clipboard.writeText(notesText()); const button = event.currentTarget; const old = button.textContent; button.textContent = 'Copied!'; setTimeout(() => { button.textContent = old; }, 2000); }
  catch { showError('Could not copy automatically. Please select and copy the notes manually.'); }
});
document.querySelector('#download').addEventListener('click', () => { const url = URL.createObjectURL(new Blob([notesText()], {type: 'text/plain;charset=utf-8'})); const link = document.createElement('a'); link.href = url; link.download = 'study-notes.txt'; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); });
const themeButton = document.querySelector('#theme-toggle');
function setTheme(theme) { document.documentElement.dataset.theme = theme; themeButton.innerHTML = theme === 'dark' ? '☀ <span>Light mode</span>' : '☾ <span>Dark mode</span>'; themeButton.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`); }
let savedTheme; try { savedTheme = localStorage.getItem('theme'); } catch {} setTheme(savedTheme || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
themeButton.addEventListener('click', () => { const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'; setTheme(theme); try { localStorage.setItem('theme', theme); } catch {} });

/* main.js — Theme toggle (loaded after base.js) */

/* Flash auto-dismiss and sidebar toggle are in base.js — do not duplicate here */

// Theme toggle (light theme was removed from CSS, so this is a no-op stub
// kept for compatibility in case light theme is re-added later)
function applyTheme(theme) {
    if (theme === 'light') {
        document.body.classList.add('light');
    } else {
        document.body.classList.remove('light');
    }
    var icon = document.getElementById('theme-icon');
    if (icon) icon.textContent = theme === 'light' ? '☀️' : '🌙';
}

function toggleTheme() {
    var current = document.body.classList.contains('light') ? 'light' : 'dark';
    var next = current === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    localStorage.setItem('theme', next);
}

// Apply saved theme on load
var savedTheme = localStorage.getItem('theme') || 'dark';
applyTheme(savedTheme);
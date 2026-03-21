import re

with open(r'c:\esport2\templates\admin.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Replace FAB Links
text = text.replace(
    '<a href="/admin?tab=dashboard" class="admin-link {% if tab==\'dashboard\' %}active{% endif %}"> Dashboard</a>',
    '<a href="/admin?tab=dashboard" class="admin-link {% if tab==\'dashboard\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/></svg> Dashboard</a>'
)
text = text.replace(
    '<a href="/admin?tab=users" class="admin-link {% if tab==\'users\' %}active{% endif %}"> Users</a>',
    '<a href="/admin?tab=users" class="admin-link {% if tab==\'users\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg> Users</a>'
)
text = text.replace(
    '<a href="/admin?tab=games" class="admin-link {% if tab==\'games\' %}active{% endif %}"> Games</a>',
    '<a href="/admin?tab=games" class="admin-link {% if tab==\'games\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="12" x2="10" y2="12"/><line x1="8" y1="10" x2="8" y2="14"/><line x1="15" y1="13" x2="15.01" y2="13"/><line x1="18" y1="11" x2="18.01" y2="11"/><rect x="2" y="6" width="20" height="12" rx="2"/></svg> Games</a>'
)
text = text.replace(
    '<a href="/admin?tab=teams" class="admin-link {% if tab==\'teams\' %}active{% endif %}"> Teams</a>',
    '<a href="/admin?tab=teams" class="admin-link {% if tab==\'teams\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg> Teams</a>'
)
text = text.replace(
    '<a href="/admin?tab=players" class="admin-link {% if tab==\'players\' %}active{% endif %}"> Players</a>',
    '<a href="/admin?tab=players" class="admin-link {% if tab==\'players\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg> Players</a>'
)
text = text.replace(
    '<a href="/admin?tab=tournaments" class="admin-link {% if tab==\'tournaments\' %}active{% endif %}"> Tournaments</a>',
    '<a href="/admin?tab=tournaments" class="admin-link {% if tab==\'tournaments\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg> Tournaments</a>'
)
text = text.replace(
    '<a href="/admin?tab=scores" class="admin-link {% if tab==\'scores\' %}active{% endif %}"> Scores</a>',
    '<a href="/admin?tab=scores" class="admin-link {% if tab==\'scores\' %}active{% endif %}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg> Scores</a>'
)
text = text.replace(
    '<a href="/" class="admin-link"> Back to Site</a>',
    '<a href="/" class="admin-link"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg> Back to Site</a>'
)
text = text.replace(
    '<a href="/logout" class="admin-link" style="color:#ef4444;"> Logout</a>',
    '<a href="/logout" class="admin-link" style="color:#ef4444;"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg> Logout</a>'
)

# Stat Grid replacement
stat_grid_pattern = """<div class="stat-grid">
    <div class="stat-card">
        <div class="stat-icon"></div>
        <div class="stat-label">Users</div>
        <div class="stat-value">{{ data.users }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon"></div>
        <div class="stat-label">Games</div>
        <div class="stat-value">{{ data.games }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon"></div>
        <div class="stat-label">Teams</div>
        <div class="stat-value">{{ data.teams }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon"></div>
        <div class="stat-label">Players</div>
        <div class="stat-value">{{ data.players }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-icon"></div>
        <div class="stat-label">Tournaments</div>
        <div class="stat-value">{{ data.tournaments }}</div>
    </div>
</div>"""

stat_grid_new = """<div class="stat-grid">
    <div class="stat-card">
        <div class="stat-header">
            <div class="stat-label">Users</div>
            <div class="stat-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg></div>
        </div>
        <div class="stat-value">{{ data.users }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-header">
            <div class="stat-label">Games</div>
            <div class="stat-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="12" x2="10" y2="12"/><line x1="8" y1="10" x2="8" y2="14"/><line x1="15" y1="13" x2="15.01" y2="13"/><line x1="18" y1="11" x2="18.01" y2="11"/><rect x="2" y="6" width="20" height="12" rx="2"/></svg></div>
        </div>
        <div class="stat-value">{{ data.games }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-header">
            <div class="stat-label">Teams</div>
            <div class="stat-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg></div>
        </div>
        <div class="stat-value">{{ data.teams }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-header">
            <div class="stat-label">Players</div>
            <div class="stat-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg></div>
        </div>
        <div class="stat-value">{{ data.players }}</div>
    </div>
    <div class="stat-card">
        <div class="stat-header">
            <div class="stat-label">Tournaments</div>
            <div class="stat-icon"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg></div>
        </div>
        <div class="stat-value">{{ data.tournaments }}</div>
    </div>
</div>"""

text = text.replace(stat_grid_pattern, stat_grid_new)

# Quick Nav replacement
# Adding Dashboard, Home, and Logout to the tuple list
old_quick_nav = """        {% for label, tab_name, icon in
        [('Users','users',''),('Games','games',''),('Teams','teams',''),('Players','players',''),('Tournaments','tournaments',''),('Scores','scores','')]
        %}
        <a href="/admin?tab={{ tab_name }}" class="quick-nav-card">
            <span class="qn-icon">{{ icon }}</span>
            <span class="qn-label">{{ label }}</span>
        </a>
        {% endfor %}"""

new_quick_nav = """        {% for label, tab_name, icon in
        [
            ('Dashboard','dashboard','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/></svg>'),
            ('Users','users','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'),
            ('Games','games','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="12" x2="10" y2="12"/><line x1="8" y1="10" x2="8" y2="14"/><line x1="15" y1="13" x2="15.01" y2="13"/><line x1="18" y1="11" x2="18.01" y2="11"/><rect x="2" y="6" width="20" height="12" rx="2"/></svg>'),
            ('Teams','teams','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'),
            ('Players','players','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'),
            ('Tournaments','tournaments','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>'),
            ('Scores','scores','<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>'),
            ('Back to Site', 'home', '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>'),
            ('Logout', 'logout', '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>')
        ]
        %}
        <a href="{% if tab_name == 'home' %}/{% elif tab_name == 'logout' %}/logout{% else %}/admin?tab={{ tab_name }}{% endif %}" class="quick-nav-card">
            <span class="qn-icon">{{ icon | safe }}</span>
            <span class="qn-label">{{ label }}</span>
        </a>
        {% endfor %}"""

text = text.replace(old_quick_nav, new_quick_nav)

with open(r'c:\esport2\templates\admin.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Injections complete")

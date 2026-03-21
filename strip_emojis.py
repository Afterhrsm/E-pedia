import sys

with open(r'c:\esport2\templates\admin.html', 'r', encoding='utf-8') as f:
    text = f.read()

emojis = ['⚙️', '📊', '👤', '🎮', '👥', '🕹️', '🏆', '⚽', '🏠', '🚪', '⚔️', '🔫', '🪂', '🏰', '🥊', '➕', '📅', '⏰', '🎞️', '🏅', '💾', '📝', '🔗', '✏️', '🕹']

for e in emojis:
    text = text.replace(e, '')

with open(r'c:\esport2\templates\admin.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Removed emojis successfully!")

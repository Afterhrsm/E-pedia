import re
with open("c:\\esport2\\templates\\game_detail.html", "r", encoding="utf-8") as f:
    content = f.read()

pattern = re.compile(r'<div class="players-expand".*?</div>\s*\{%\s*endif\s*%\}', re.DOTALL)

def repl(match):
    s = match.group(0)
    id_match = re.search(r'id="(px-[^"]+)"', s)
    the_id = id_match.group(1) if id_match else ""
    return f'''<div class="players-expand" id="{the_id}">
                        <div class="player-grid-pro">
                            {{% for p in tplayers %}}
                            <a href="/player/{{{{ p.player_id }}}}" style="text-decoration:none;">
                                <div class="pro-card">
                                    <div class="pro-card-image">
                                        {{% if p.image %}}
                                            <img src="data:image/png;base64,{{{{ p.image }}}}" alt="{{{{ p.nickname }}}}">
                                        {{% else %}}
                                            <div class="p-avatar" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;font-size:40px;color:#444;">👤</div>
                                        {{% endif %}}
                                        <div class="pro-card-fav">
                                            <svg viewBox="0 0 24 24" fill="none"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="white"/></svg>
                                        </div>
                                    </div>
                                    <div class="pro-card-info">
                                        <h3 class="pro-card-name">{{{{ p.nickname }}}}</h3>
                                        <p class="pro-card-lane">{{{{ p.role or 'Player' }}}}</p>
                                    </div>
                                </div>
                            </a>
                            {{% endfor %}}
                        </div>
                    </div>
                    {{% endif %}}'''

new_content = pattern.sub(repl, content)

with open("c:\\esport2\\templates\\game_detail.html", "w", encoding="utf-8") as f:
    f.write(new_content)

print("HTML Updated.")

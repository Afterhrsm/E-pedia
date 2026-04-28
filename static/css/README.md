# CSS Split — Esports Hub

## สรุปการแยกไฟล์

ไฟล์ `style.css` ต้นฉบับ **8,213 บรรทัด** → แยกเป็น **12 ไฟล์** + 1 main.css

| ไฟล์ | บรรทัด | ใช้กับหน้า |
|------|--------|-----------|
| `base.css` | 446 | ทุกหน้า — reset, body, layout, buttons, table, flash, curtain, scroll reveal, footer |
| `sidebar.css` | 305 | ทุกหน้า — sidebar nav, resizer, toggle, brand |
| `home.css` | 855 | `index.html` — search, quick access, match hero banner, live ticker, stat counters |
| `games.css` | 588 | `games.html` + `game_detail.html` — games grid, game cards, LP grid |
| `teams.css` | 562 | `teams.html` — mosaic layout, featured/small cards + responsive |
| `team-detail.css` | 1,614 | `team_detail.html` — hero, carousel, flip cards, game tabs + responsive |
| `players.css` | 882 | `player_detail.html` — hero, info cards, bio, achievements, equipment + responsive |
| `tournaments.css` | 987 | `tournaments.html` + `tournament_detail.html` — list, match cards, voting |
| `admin.css` | 983 | `admin.html` — modals, tables, forms, stat cards, dashboard |
| `profile.css` | 186 | `Profile.html` — hero, avatar, favorite grids |
| `match-detail.css` | 356 | `match_detail.html` — hero matchup, voting, info grid |
| `login.css` | 254 | `login.html` — glass card, bg video, login form |

## สิ่งที่ทำ

- **แยกตามหน้า** — แต่ละไฟล์มีเฉพาะ CSS ที่หน้านั้นใช้
- **ลบ light theme** — เอา `body.light` ทั้ง **53 blocks** ออกหมด
- **รวม media queries** — responsive อยู่ท้ายไฟล์ (teams, team-detail, players)
- **ลบ CSS ซ้ำ** — deduplicate rule blocks ที่ประกาศซ้ำ

## วิธีใช้

### Option A: Import ทั้งหมด (เหมือนเดิม)
```html
<link rel="stylesheet" href="css/main.css">
```

### Option B: Import เฉพาะที่ต้องการ (เร็วกว่า)
```html
<!-- ทุกหน้าต้องมี -->
<link rel="stylesheet" href="css/base.css">
<link rel="stylesheet" href="css/sidebar.css">

<!-- เพิ่มเฉพาะหน้านั้นๆ เช่น games -->
<link rel="stylesheet" href="css/games.css">
```

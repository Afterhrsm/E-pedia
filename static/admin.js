/* admin.js — Main Admin Panel Logic */

/* ─── Sidebar Toggle (Mobile) ─── */
function openSidebar() {
    var sb = document.getElementById('adminSidebar');
    var ov = document.getElementById('sidebarOverlay');
    if (sb) sb.classList.add('open');
    if (ov) ov.classList.add('active');
}

function closeSidebar() {
    var sb = document.getElementById('adminSidebar');
    var ov = document.getElementById('sidebarOverlay');
    if (sb) sb.classList.remove('open');
    if (ov) ov.classList.remove('active');
}

/* ─── Dashboard Animations ─── */
document.addEventListener('DOMContentLoaded', function() {
    // Heatmap grid generation
    var grid = document.getElementById('heatmapGrid');
    if (grid) {
        var levels = ['l1','l2','l3','l4','l5'];
        var pattern = [1,2,1,3,2,4,2,3,5,4,3,1,3,5,4,2,1,3,4,5,3,2,1,2,3,4,2,1,5,3,2,4,3,1,2,5];
        for (var i = 0; i < 36; i++) {
            var cell = document.createElement('div');
            cell.className = 'heatmap-cell ' + levels[(pattern[i] || 1) - 1];
            grid.appendChild(cell);
        }
    }

    // Prize pool progress bar animation
    var fill = document.getElementById('prizeProgress');
    if (fill) {
        setTimeout(function() { fill.style.width = '72%'; }, 300);
    }
});
// Table Search Filter
function filterTable(inputElement, tableId) {
    var filter = inputElement.value.toLowerCase();
    var table = document.getElementById(tableId);
    if (!table) return;
    var tr = table.getElementsByTagName("tr");

    // Loop through all table rows, and hide those who don't match the search query
    // Start from 1 to skip the header row
    for (var i = 1; i < tr.length; i++) {
        var row = tr[i];
        if (row.classList.contains('no-records')) continue; // Skip empty row indicator
        
        var textContent = row.textContent || row.innerText;
        if (textContent.toLowerCase().indexOf(filter) > -1) {
            row.style.display = "";
        } else {
            row.style.display = "none";
        }
    }
}

// Table Sorting
function sortTable(tableId, n) {
    var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
    table = document.getElementById(tableId);
    switching = true;
    dir = "asc"; 
    
    while (switching) {
        switching = false;
        rows = table.rows;
        
        for (i = 1; i < (rows.length - 1); i++) {
            shouldSwitch = false;
            x = rows[i].getElementsByTagName("TD")[n];
            y = rows[i + 1].getElementsByTagName("TD")[n];
            
            if (!x || !y) continue;
            
            var xContent = x.innerHTML.toLowerCase();
            var yContent = y.innerHTML.toLowerCase();
            
            // Try parsing as number for numeric columns (like ID)
            var xNum = parseFloat(xContent);
            var yNum = parseFloat(yContent);
            
            if (!isNaN(xNum) && !isNaN(yNum)) {
                if (dir == "asc") {
                    if (xNum > yNum) { shouldSwitch = true; break; }
                } else if (dir == "desc") {
                    if (xNum < yNum) { shouldSwitch = true; break; }
                }
            } else {
                if (dir == "asc") {
                    if (xContent > yContent) { shouldSwitch = true; break; }
                } else if (dir == "desc") {
                    if (xContent < yContent) { shouldSwitch = true; break; }
                }
            }
        }
        if (shouldSwitch) {
            rows[i].parentNode.insertBefore(rows[i + 1], rows[i]);
            switching = true;
            switchcount++;
        } else {
            if (switchcount == 0 && dir == "asc") {
                dir = "desc";
                switching = true;
            }
        }
    }
}

// Global Modals
window.openModal = function(id) {
    var el = document.getElementById(id);
    if (el) {
        el.classList.add('show', 'open');
        el.style.display = 'block';
    }
    document.body.classList.add('modal-open');
}

window.closeModal = function(id) {
    var el = document.getElementById(id);
    if (el) {
        el.classList.remove('show', 'open');
        el.style.display = 'none';
    }
    document.body.classList.remove('modal-open');
}

// Close modals when clicking outside
window.onclick = function(event) {
    if (event.target.classList.contains('admin-modal') || event.target.classList.contains('modal-overlay')) {
        event.target.classList.remove('show', 'open');
        event.target.style.display = "none";
        document.body.classList.remove('modal-open');
    }
}

// Form Pre-fillers for Edit Modals
function openEditTeam(btn) {
    console.log('openEditTeam called');
    document.getElementById('editTeamForm').action = "/admin/edit_team/" + btn.getAttribute('data-id');
    document.getElementById('et_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('et_short').value = btn.getAttribute('data-short') || '';
    document.getElementById('et_year').value = btn.getAttribute('data-year') || '';
    document.getElementById('et_desc').value = btn.getAttribute('data-desc') || '';
    document.getElementById('et_achievements').value = btn.getAttribute('data-achievements') || '';
    document.getElementById('et_ig').value = btn.getAttribute('data-ig') || '';
    document.getElementById('et_yt').value = btn.getAttribute('data-yt') || '';
    document.getElementById('et_color').value = btn.getAttribute('data-color') || '#ffffff';
    document.getElementById('et_stat1').value = btn.getAttribute('data-stat1') || 0;
    document.getElementById('et_stat2').value = btn.getAttribute('data-stat2') || 0;
    document.getElementById('et_stat3').value = btn.getAttribute('data-stat3') || 0;
    document.getElementById('et_stat4').value = btn.getAttribute('data-stat4') || 0;
    document.getElementById('et_stat5').value = btn.getAttribute('data-stat5') || 0;
    document.getElementById('et_stat6').value = btn.getAttribute('data-stat6') || 0;
    
    // Checkboxes for tournaments
    var tIds = (btn.getAttribute('data-tourneys') || '').split(',');
    document.querySelectorAll('.et-tourney-cb').forEach(function(cb) {
        cb.checked = tIds.includes(cb.value);
    });
    
    openModal('editTeamModal');
}

function openEditPlayer(btn) {
    document.getElementById('editPlayerForm').action = "/admin/edit_player/" + btn.getAttribute('data-id');
    document.getElementById('ep_nick').value = btn.getAttribute('data-nick') || '';
    document.getElementById('ep_role').value = btn.getAttribute('data-role') || '';
    document.getElementById('ep_nationality').value = btn.getAttribute('data-nat') || 'TH';
    document.getElementById('ep_team').value = btn.getAttribute('data-team') || '';
    document.getElementById('ep_game').value = btn.getAttribute('data-game') || '';
    document.getElementById('ep_instagram').value = btn.getAttribute('data-ig') || '';
    document.getElementById('ep_youtube').value = btn.getAttribute('data-yt') || '';
    document.getElementById('ep_bio').value = btn.getAttribute('data-bio') || '';
    document.getElementById('ep_achievements').value = btn.getAttribute('data-achievements') || '';
    
    document.getElementById('ep_mouse').value = btn.getAttribute('data-mouse') || '';
    document.getElementById('ep_keyboard').value = btn.getAttribute('data-keyboard') || '';
    document.getElementById('ep_headset').value = btn.getAttribute('data-headset') || '';
    document.getElementById('ep_mousepad').value = btn.getAttribute('data-mousepad') || '';
    document.getElementById('ep_monitor').value = btn.getAttribute('data-monitor') || '';
    
    document.getElementById('ep_stat1').value = btn.getAttribute('data-stat1') || 0;
    document.getElementById('ep_stat2').value = btn.getAttribute('data-stat2') || 0;
    document.getElementById('ep_stat3').value = btn.getAttribute('data-stat3') || 0;
    document.getElementById('ep_stat4').value = btn.getAttribute('data-stat4') || 0;
    document.getElementById('ep_stat5').value = btn.getAttribute('data-stat5') || 0;
    document.getElementById('ep_stat6').value = btn.getAttribute('data-stat6') || 0;
    
    openModal('editPlayerModal');
}

function openEditTournament(btn) {
    document.getElementById('editTournamentForm').action = "/admin/edit_tournament/" + btn.getAttribute('data-id');
    document.getElementById('et_t_id').value = btn.getAttribute('data-id') || '';
    document.getElementById('et_t_name').value = btn.getAttribute('data-name') || '';
    document.getElementById('et_t_game').value = btn.getAttribute('data-game') || '';
    document.getElementById('et_t_location').value = btn.getAttribute('data-location') || '';
    document.getElementById('et_t_date').value = btn.getAttribute('data-date') || '';
    openModal('editTournamentModal');
}

function openEditMatch(btn) {
    document.getElementById('editMatchForm').action = "/admin/edit_match/" + btn.getAttribute('data-id');
    document.getElementById('em_tournament').value = btn.getAttribute('data-tournament') || '';
    document.getElementById('em_team1').value = btn.getAttribute('data-team1') || '';
    document.getElementById('em_team2').value = btn.getAttribute('data-team2') || '';
    document.getElementById('em_date').value = btn.getAttribute('data-date') || '';
    document.getElementById('em_time').value = btn.getAttribute('data-time') || '';
    
    // Scores
    var s1 = document.getElementById('s1-' + btn.getAttribute('data-id'));
    var s2 = document.getElementById('s2-' + btn.getAttribute('data-id'));
    document.getElementById('em_score1').value = s1 ? s1.value : '';
    document.getElementById('em_score2').value = s2 ? s2.value : '';
    
    document.getElementById('em_highlight').value = btn.getAttribute('data-highlight') || '';
    
    openModal('editMatchModal');
}

// Live Score Saving (AJAX)
function saveScore(btn) {
    var matchId = btn.getAttribute('data-id');
    var s1 = document.getElementById('s1-' + matchId).value;
    var s2 = document.getElementById('s2-' + matchId).value;
    var badge = document.getElementById('badge-' + matchId);
    
    btn.textContent = "...";
    
    fetch('/admin/update_score/' + matchId, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'team1_score=' + s1 + '&team2_score=' + s2
    }).then(res => res.json()).then(data => {
        btn.textContent = "Save";
        if (data.success) {
            if (badge) {
                badge.classList.add('show');
                setTimeout(() => badge.classList.remove('show'), 2000);
            }
        } else {
            alert('Error updating score');
        }
    }).catch(err => {
        btn.textContent = "Save";
        alert('Network error');
    });
}
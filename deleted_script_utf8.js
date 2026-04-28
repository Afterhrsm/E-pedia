    function openEditTeam(btn) {
        document.getElementById('et_name').value = btn.getAttribute('data-name');
        document.getElementById('et_short').value = btn.getAttribute('data-short');
        document.getElementById('et_year').value = btn.getAttribute('data-year');
        document.getElementById('et_desc').value = btn.getAttribute('data-desc');
        var tournamentId = btn.getAttribute('data-tourney');
        var ts = document.getElementById('et_tournament');
        for (var i = 0; i < ts.options.length; i++) ts.options[i].selected = ts.options[i].value == tournamentId;
        document.getElementById('editTeamForm').action = '/admin/edit_team/' + btn.getAttribute('data-id');
        document.getElementById('editTeamModal').classList.add('open');
    }
    function openEditPlayer(btn) {
        document.getElementById('ep_nick').value = btn.getAttribute('data-nick');
        document.getElementById('ep_bio').value = btn.getAttribute('data-bio');
        document.getElementById('ep_achievements').value = btn.getAttribute('data-achievements');
        document.getElementById('ep_instagram').value = btn.getAttribute('data-ig');
        document.getElementById('ep_youtube').value = btn.getAttribute('data-yt');
        document.getElementById('ep_cover').value = btn.getAttribute('data-cover');
        document.getElementById('ep_nationality').value = btn.getAttribute('data-nat');
        var role = btn.getAttribute('data-role');
        var teamId = btn.getAttribute('data-team');
        var gameId = btn.getAttribute('data-game');
        var rs = document.getElementById('ep_role');
        var ts = document.getElementById('ep_team');
        var gs = document.getElementById('ep_game');
        for (var i = 0; i < rs.options.length; i++) rs.options[i].selected = rs.options[i].value === role;
        for (var i = 0; i < ts.options.length; i++) ts.options[i].selected = ts.options[i].value == teamId;
        for (var i = 0; i < gs.options.length; i++) gs.options[i].selected = gs.options[i].value == gameId;
        document.getElementById('editPlayerForm').action = '/admin/edit_player/' + btn.getAttribute('data-id');
        document.getElementById('editPlayerModal').classList.add('open');
    }
    function closeModal(id) { document.getElementById(id).classList.remove('open'); }
    document.querySelectorAll('.modal-overlay').forEach(function (el) {
        el.addEventListener('click', function (e) { if (e.target === el) el.classList.remove('open'); });
    });

    // Teleport modals to <body> so they escape overflow:hidden containers
    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('.modal-overlay').forEach(function (el) {
            document.body.appendChild(el);
        });
    });

    // --- MATCH SCORES ---
    function saveScore(btn) {
        var matchId = btn.getAttribute('data-id');
        var s1 = document.getElementById('s1-' + matchId).value;
        var s2 = document.getElementById('s2-' + matchId).value;
        if (s1 === '' || s2 === '') { alert('α╕üα╕úα╕╕α╕ôα╕▓α╕üα╕úα╕¡α╕üα╕¬α╕üα╕¡α╕úα╣îα╣âα╕½α╣ëα╕äα╕úα╕Ü'); return; }
        fetch('/admin/update_score/' + matchId, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ team1_score: parseInt(s1), team2_score: parseInt(s2) })
        }).then(function (res) {
            if (res.ok) {
                var b = document.getElementById('badge-' + matchId);
                b.classList.add('show');
                setTimeout(function () { b.classList.remove('show'); }, 2000);
            }
        });
    }

    // --- ADMIN MODALS ---
    function openModal(modalId) {
        document.getElementById(modalId).classList.add('show');
    }

    function closeModal(modalId) {
        var modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('show');
        } else {
            console.error('Modal ID not found:', modalId);
        }
    }

    window.onclick = function (event) {
        const adminModals = document.querySelectorAll('.admin-modal, .modal-overlay');
        adminModals.forEach(function (modal) {
            if (event.target == modal) {
                modal.classList.remove('show');
                modal.classList.remove('open');
            }
        });
    };
    // --- TABLE SEARCH ---
    function filterTable(inputMenu, tableId) {
        let filter = inputMenu.value.toUpperCase();
        let table = document.getElementById(tableId);
        if (!table) return;
        let tr = table.getElementsByTagName("tr");
        for (let i = 1; i < tr.length; i++) {
            let rowText = tr[i].textContent || tr[i].innerText;
            if (rowText.toUpperCase().indexOf(filter) > -1) {
                tr[i].style.display = "";
            } else {
                tr[i].style.display = "none";
            }
        }
    }
    // --- TABLE SORT ---
    function sortTable(tableId, n) {
        var table, rows, switching, i, x, y, shouldSwitch, dir, switchcount = 0;
        table = document.getElementById(tableId);
        if (!table) return;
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
                let cmpX = isNaN(x.innerText) ? x.innerText.toLowerCase() : parseFloat(x.innerText);
                let cmpY = isNaN(y.innerText) ? y.innerText.toLowerCase() : parseFloat(y.innerText);
                if (dir == "asc") {
                    if (cmpX > cmpY) { shouldSwitch = true; break; }
                } else if (dir == "desc") {
                    if (cmpX < cmpY) { shouldSwitch = true; break; }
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

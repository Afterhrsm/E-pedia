function toggleTeam(id, row) {
    var panel = document.getElementById(id);
    if (!panel) return;
    var isOpen = panel.classList.contains('open');
    panel.classList.toggle('open', !isOpen);
    row.classList.toggle('open', !isOpen);
}
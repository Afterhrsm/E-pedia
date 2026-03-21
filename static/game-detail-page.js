/* game-detail-page.js — Teams & Players expand/collapse */
function toggleTeamCard(id) {
    var panel = document.getElementById('pp-' + id);
    var icon = document.getElementById('icon-' + id);
    if (!panel) return;
    panel.classList.toggle('open');
    if (icon) icon.classList.toggle('open');
}

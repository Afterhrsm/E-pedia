/* index-teams-scroll.js — Teams row horizontal scroll + drag */
(function () {
    var row = document.querySelector('.teams-row');
    if (!row) return;

    // wheel → horizontal
    row.addEventListener('wheel', function (e) {
        e.preventDefault();
        row.scrollLeft += e.deltaY + e.deltaX;
    }, { passive: false });

    // drag to scroll
    var down = false, startX, startScroll;
    row.addEventListener('mousedown', function (e) {
        down = true;
        startX = e.clientX;
        startScroll = row.scrollLeft;
        row.style.cursor = 'grabbing';
    });
    window.addEventListener('mousemove', function (e) {
        if (!down) return;
        row.scrollLeft = startScroll - (e.clientX - startX);
    });
    window.addEventListener('mouseup', function () {
        down = false;
        row.style.cursor = 'grab';
    });
    row.style.cursor = 'grab';
})();

/* bg-crossfade.js — Shared background video crossfade */
(function () {
    var vids = document.querySelectorAll('.bg-vid');
    if (!vids.length) return;

    vids[0].play();

    vids.forEach(function (vid, i) {
        vid.addEventListener('ended', function () {
            var next = (i + 1) % vids.length;
            vids[next].currentTime = 0;
            vids[next].play();
            vids[next].classList.add('active');
            vids[i].classList.remove('active');
        });

        vid.addEventListener('error', function () {
            var next = (i + 1) % vids.length;
            vids[next].currentTime = 0;
            vids[next].play();
            vids[next].classList.add('active');
            vids[i].classList.remove('active');
        });
    });
})();

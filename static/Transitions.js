// PAGE TRANSITION — FADE IN/OUT (fixed: navigation is guaranteed)
(function () {
    var content = document.querySelector('.content');
    if (!content) return;

    content.classList.add('page-transition');

    document.addEventListener('click', function (e) {
        var link = e.target.closest('a');
        if (!link) return;

        var href = link.getAttribute('href');
        if (!href) return;

        // skip external, anchor, javascript:, mailto
        if (
            href.startsWith('http') ||
            href.startsWith('#') ||
            href.startsWith('javascript') ||
            href.startsWith('mailto')
        ) return;

        // skip modifier keys (new tab, etc.)
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;

        // skip links inside <form> — let the form handle submission
        if (link.closest('form')) return;

        e.preventDefault();

        // guarantee navigation even if classList or animation fails
        try {
            content.classList.add('page-fade-out');
        } catch (_) { /* ignore */ }

        setTimeout(function () {
            window.location.href = href;
        }, 200);
    });
})();